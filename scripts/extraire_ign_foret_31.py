"""Extraire les deux couches WFS du pilote dans un nouveau dossier."""
import concurrent.futures
import hashlib
import json
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

SOURCES = [
    ('IGNF_MASQUE-FORET.2021-2023:masque_foret', 'id', 'code_dpt', 18310, 'foret'),
    ('ADMINEXPRESS-COG.2025:commune', 'code_insee', 'code_insee_du_departement', 586, 'communes'),
]


def extract(layer, key, filter_key, expected, prefix, out, size=1000):
    def page(offset):
        count = min(size, expected - offset)
        query = dict(SERVICE='WFS', VERSION='2.0.0', REQUEST='GetFeature', TYPENAMES=layer,
                     COUNT=count, STARTINDEX=offset, SORTBY=key+' A', CQL_FILTER=f"{filter_key}='31'",
                     SRSNAME='EPSG:2154', OUTPUTFORMAT='application/json')
        url = 'https://data.geopf.fr/wfs/ows?' + urllib.parse.urlencode(query)
        with urllib.request.urlopen(url, timeout=30) as resp:
            raw = resp.read()
        data = json.loads(raw)
        features = data['features']
        if (data['numberMatched'] != expected or data['numberReturned'] != count
                or len(features) != count):
            raise ValueError(f'Pagination incohérente : {prefix}, offset {offset}')
        if not data['crs']['properties']['name'].endswith('::2154'):
            raise ValueError(f'Projection inattendue : {prefix}, offset {offset}')
        if any(f['properties'][filter_key] != '31' for f in features):
            raise ValueError(f'Département inattendu : {prefix}, offset {offset}')
        name = f'{prefix}-{offset:05}.json'
        (out / name).write_bytes(raw)
        return ({'file': name, 'url': url, 'sha256': hashlib.sha256(raw).hexdigest(),
                 'count': count}, [f['properties'][key] for f in features])

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
        results = list(executor.map(page, range(0, expected, size)))
    ids = [identifier for _, keys in results for identifier in keys]
    if len(ids) != expected or ids != sorted(set(ids)):
        raise ValueError(f'Identifiants manquants, dupliqués ou désordonnés : {prefix}')
    return [metadata for metadata, _ in results]


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        raise ValueError('Utiliser un dossier vide pour chaque extraction')
    pages = [page for source in SOURCES for page in extract(*source, out)]
    metadata = {'utc': datetime.now(timezone.utc).isoformat(), 'pages': pages}
    (out / 'pages.json').write_text(json.dumps(metadata, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
