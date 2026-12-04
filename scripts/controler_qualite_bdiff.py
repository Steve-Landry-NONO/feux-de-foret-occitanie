"""Qualification BDIFF en lecture seule, sans collecte ni jointure."""
import argparse
import csv
import hashlib
import io
import json
import re
import zipfile
import zlib
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal, DecimalException, InvalidOperation
from pathlib import Path

OCC = set('09 11 12 30 31 32 34 46 48 65 66 81 82'.split())
REQUIRED = {'Année', 'Numéro', 'Département', 'Code INSEE', 'Date de première alerte', 'Surface parcourue (m2)'}
TOTAL = 'Surface parcourue (m2)'
ANNEXES = {'Incendies.csv', 'Mention légales.pdf', 'Définitions.pdf'}
NOM_ARCHIVE = re.compile(r'bdiff_(?:occitanie_)?([0-9]{4})\.zip')


def controler(path, entry, year):
    path = Path(path)
    r = {'fichier': path.name, 'annee': year, 'erreurs': {}, 'provenance_tls': 'NON_VALIDEE', 'validation_collective': 'EN_ATTENTE'}
    errors = Counter()
    try:
        raw = path.read_bytes()
        r['sha256'] = hashlib.sha256(raw).hexdigest()
        r['integrite'] = 'NON_CONTROLEE' if entry is None else 'CONFORME' if entry.get('sha256') == r['sha256'] else 'ECHEC'
        if r['integrite'] == 'ECHEC': errors['BDF-05'] += 1
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            names = z.namelist()
            if set(names) != ANNEXES or len(names) != len(ANNEXES) or z.testzip():
                raise ValueError('Structure ZIP ou CRC invalide')
            r['annexes_sha256'] = {n: hashlib.sha256(z.read(n)).hexdigest() for n in sorted(ANNEXES - {'Incendies.csv'})}
            if any(not z.read(n).startswith(b'%PDF-') for n in r['annexes_sha256']): raise ValueError('Signature PDF invalide')
            reader = csv.reader(io.StringIO(z.read('Incendies.csv').decode('utf-8-sig')), delimiter=';', strict=True)
            count, filters, header = next(reader), next(reader), next(reader)
            if not REQUIRED <= set(header) or len(set(header)) != len(header): raise ValueError('Colonnes manquantes ou dupliquées')
            r['colonnes'] = header
            expected = {f'Date de première alerte, de : {year}-01-01 00:00:00', f"Date de première alerte, jusqu'à : {year}-12-31 23:59:00", 'Région administrative : OCCITANIE', 'Type de feu : F'}
            if not expected <= set(filters): errors['BDF-04_filtres'] += 1
            declared = re.search(r':\s*(\d+)\s*$', count[0]) if len(count) == 1 else None
            rows = list(reader)
            r['lignes'] = len(rows)
            if not declared or int(declared.group(1)) != len(rows): errors['BDF-06_effectif'] += 1
            if not rows: errors['BDF-06_vide'] += 1
            missing, deps, keys, dates = Counter(), Counter(), Counter(), []
            surfaces = [c for c in header if c.endswith('(m2)')]
            r['unite_surface'] = 'm2'
            r['surfaces'] = {c: {'vides': 0, 'zeros': 0, 'invalides': 0, 'negatives': 0, 'somme': Decimal(0), 'valides': 0} for c in surfaces}
            coherence = Counter()
            for values in rows:
                if len(values) != len(header): errors['BDF-06_largeur'] += 1; continue
                row = dict(zip(header, (v.strip() for v in values)))
                missing.update(c for c,v in row.items() if not v)
                key = (row['Année'], row['Numéro'])
                if not key[1]: errors['BDF-01_identifiant_vide'] += 1
                else: keys[key] += 1
                if key[0] != str(year): errors['BDF-04_annee'] += 1
                dep, commune = row['Département'], row['Code INSEE']
                deps[dep] += 1
                if dep not in OCC or not re.fullmatch(r'[0-9]{5}', commune) or not commune.startswith(dep): errors['BDF-07_territoire'] += 1
                try:
                    d = datetime.strptime(row['Date de première alerte'], '%Y-%m-%d %H:%M:%S')
                    dates.append(d.date().isoformat())
                    if d.year != year: errors['BDF-04_date'] += 1
                except ValueError: errors['BDF-02_date'] += 1
                nums = {}
                for c in surfaces:
                    v, s = row[c], r['surfaces'][c]
                    if not v:
                        s['vides'] += 1
                        if c == TOTAL: errors['BDF-02_surface_totale'] += 1
                        continue
                    try:
                        n = Decimal(v.replace(',', '.'))
                        if not n.is_finite(): raise InvalidOperation
                    except InvalidOperation:
                        s['invalides'] += 1; errors['BDF-03_surface_invalide'] += 1; continue
                    if n < 0: s['negatives'] += 1; errors['BDF-03_surface_negative'] += 1; continue
                    s['valides'] += 1; s['zeros'] += int(n == 0); s['somme'] += n; nums[c] = n
                if TOTAL in nums:
                    for c,n in nums.items():
                        if c != TOTAL and n > nums[TOTAL]: coherence[c] += 1
            errors['BDF-01_doublons'] = sum(n-1 for n in keys.values())
            r.update(identifiants_uniques=len(keys), departements=dict(sorted(deps.items())), dates=[min(dates),max(dates)] if dates else [], valeurs_manquantes={c:missing[c] for c in header}, composantes_superieures_total=dict(coherence))
    except (OSError, ValueError, zipfile.BadZipFile, csv.Error, StopIteration,
            RuntimeError, DecimalException, EOFError, zlib.error) as exc:
        errors['BDF-06_lecture'] += 1; r['detail_lecture'] = type(exc).__name__
    for s in r.get('surfaces', {}).values():
        s['somme'] = str(s['somme']) if s['valides'] and not errors.get('BDF-06_lecture') else None
    r['avertissements'] = {'composantes_superieures_total': r.get('composantes_superieures_total', {})}
    r['erreurs'] = dict(errors)
    r['statut'] = 'ECHEC' if any(errors.values()) else 'NON_CONTROLE' if r.get('integrite') == 'NON_CONTROLEE' else 'CONFORME_SUR_REGLES_BLOQUANTES'
    return r


def annee_archive(nom):
    match = NOM_ARCHIVE.fullmatch(nom) if isinstance(nom, str) else None
    if not match or int(match[1]) == 0:
        raise ValueError('Nom archive invalide')
    return int(match[1])


def objet_unique(paires):
    objet = {}
    for cle, valeur in paires:
        if cle in objet:
            raise ValueError('Clé JSON dupliquée')
        objet[cle] = valeur
    return objet


def constante_json_invalide(valeur):
    raise ValueError(f'Constante JSON invalide : {valeur}')


def lire_manifeste(path):
    data = json.loads(path.read_text(encoding='utf-8-sig'),
                      object_pairs_hook=objet_unique, parse_constant=constante_json_invalide)
    if not isinstance(data, dict) or 'sorties_sha256' in data or not isinstance(data.get('extractions'), list) or not data['extractions']:
        raise ValueError('Structure manifeste invalide')
    entries = {}
    annees, empreintes = set(), set()
    for e in data['extractions']:
        if not isinstance(e, dict) or not isinstance(e.get('sha256'), str) or not re.fullmatch(r'[0-9a-f]{64}', e['sha256']):
            raise ValueError('Entrée manifeste invalide')
        annee = annee_archive(e.get('fichier'))
        if 'annee' in e and (type(e['annee']) is not int or e['annee'] != annee):
            raise ValueError('Millésime manifeste incohérent')
        if annee in annees or e['sha256'] in empreintes:
            raise ValueError('Entrée manifeste ambiguë')
        annees.add(annee)
        empreintes.add(e['sha256'])
        entries[e['fichier']] = e
    return entries


class Parseur(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError('Arguments CLI invalides')


def main():
    p = Parseur(description=__doc__, allow_abbrev=False)
    p.add_argument('archives', nargs='+', type=Path)
    p.add_argument('--manifest', type=Path)
    p.add_argument('--commit-source', required=True)
    rapport = {'date_execution': datetime.now(timezone.utc).date().isoformat(),
               'commit_source': None, 'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               'resultats': [], 'erreurs_globales': []}
    try:
        a = p.parse_args()
        rapport['commit_source'] = a.commit_source
        if not a.commit_source.strip():
            raise ValueError('Commit source vide')
        annees = [annee_archive(f.name) for f in a.archives]
        if len(set(annees)) != len(annees):
            raise ValueError('Millésimes archives dupliqués')
        entries = None if a.manifest is None else lire_manifeste(a.manifest)
        for f, annee in zip(a.archives, annees):
            entry = None if entries is None else entries.get(f.name, {})
            rapport['resultats'].append(controler(f, entry, annee))
    except (OSError, ValueError, RecursionError) as exc:
        rapport['erreurs_globales'].append(type(exc).__name__)
        rapport['resultats'] = [{'statut': 'ECHEC', 'erreurs': {'BDF-entree': 1}}]
    results = rapport['resultats']
    code = 1 if rapport['erreurs_globales'] or any(r['statut']=='ECHEC' for r in results) else 2 if any(r['statut']=='NON_CONTROLE' for r in results) else 0
    rapport['code_sortie'] = code
    print(json.dumps(rapport, ensure_ascii=True, indent=2, allow_nan=False))
    return code


if __name__ == '__main__':
    raise SystemExit(main())
