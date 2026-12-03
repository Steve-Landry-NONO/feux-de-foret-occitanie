"""Qualifier en lecture seule le lot COG Occitanie et son raccord annuel BDIFF."""
import argparse
import csv
import hashlib
import io
import json
import re
import sys
import zipfile
import zlib
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path

COMMUNES = {year: f'occitanie_communes_{year}.csv' for year in (2024, 2025)}
DEPARTEMENTS = 'occitanie_departements_2025.csv'
MOUVEMENTS = 'mouvements_communes_2024_2025.csv'
ECARTS = 'ecarts_communes_2024_2025.csv'
SCHEMAS = {
    **{name: 'COM DEP REG TYPECOM LIBELLE NCC'.split() for name in COMMUNES.values()},
    DEPARTEMENTS: 'DEP REG LIBELLE NCC'.split(),
    MOUVEMENTS: 'DATE_EFF MOD TYPECOM_AV COM_AV LIBELLE_AV TYPECOM_AP COM_AP LIBELLE_AP'.split(),
    ECARTS: 'COM statut libelle_2024 libelle_2025 dep_2024 dep_2025'.split(),
}
OCCITANIE = set('09 11 12 30 31 32 34 46 48 65 66 81 82'.split())
ARCHIVES = {'v_commune_2024.csv': 2024, 'cog_ensemble_2025_csv.zip': 2025}
SOURCES = {'v_commune_2024.csv': 2024, 'v_commune_2025.csv': 2025, 'v_departement_2025.csv': 2025}
TYPES = {'COM', 'COMD', 'COMA', 'ARM'}
ERREURS_LECTURE = (OSError, ValueError, TypeError, KeyError, csv.Error,
                   zipfile.BadZipFile, RuntimeError, EOFError, zlib.error)


def exiger(condition, message):
    if not condition:
        raise ValueError(message)


def sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def objet_unique(pairs):
    result = {}
    for key, value in pairs:
        exiger(key not in result, f'Clé JSON dupliquée : {key}')
        result[key] = value
    return result


def lire_json(raw):
    def constante(value):
        raise ValueError(f'Constante JSON interdite : {value}')

    value = json.loads(raw.decode('utf-8-sig'), object_pairs_hook=objet_unique,
                       parse_constant=constante)
    exiger(isinstance(value, dict), 'Objet JSON attendu')
    return value


def lire_csv(raw, schema, *, delimiter=',', strict_schema=True):
    reader = csv.DictReader(io.StringIO(raw.decode('utf-8-sig'), newline=''),
                            delimiter=delimiter, strict=True)
    names = reader.fieldnames or []
    exiger(len(names) == len(set(names)) and (names == schema if strict_schema else
                                             set(schema) <= set(names)),
           f'Schéma CSV invalide : {names}')
    rows = []
    for row in reader:
        exiger(None not in row and None not in row.values(), f'Largeur CSV invalide ligne {reader.line_num}')
        rows.append(row)
    return rows


def verifier_entree(entry, millesime=None):
    exiger(isinstance(entry, dict), 'Entrée de manifeste invalide')
    checksum = entry.get('sha256')
    exiger(isinstance(checksum, str) and re.fullmatch('[0-9a-f]{64}', checksum),
           'SHA-256 absent ou invalide')
    if millesime is not None:
        exiger(entry.get('millesime') == millesime and
               type(entry.get('octets')) is int and entry['octets'] > 0,
               'Millésime ou taille source invalide')


def indexer(rows, cle, *, contexte):
    result = {}
    for row in rows:
        key = cle(row)
        exiger(key not in result, f'{contexte} : clé dupliquée {key}')
        result[key] = row
    return result


def verifier_manifeste(m):
    sorties = m['sorties_sha256']
    exiger(isinstance(sorties, dict) and sorties.keys() == SCHEMAS.keys(),
           'Liste des sorties attendues incorrecte')
    for digest in sorties.values():
        verifier_entree({'sha256': digest})
    for key in ('producteur', 'catalogue', 'licence_catalogue', 'date_collecte_utc'):
        exiger(isinstance(m.get(key), str) and m[key].strip(), f'Métadonnée requise : {key}')
    exiger(datetime.fromisoformat(m['date_collecte_utc']).utcoffset() is not None,
           'Horodatage de collecte sans fuseau')
    for group, expected in (('archives', ARCHIVES), ('sources', SOURCES)):
        entries = m.get(group)
        exiger(isinstance(entries, list) and all(isinstance(e, dict) for e in entries),
               f'Liste {group} invalide')
        indexed = indexer(entries, lambda row: row['fichier'], contexte=group)
        exiger(indexed.keys() == expected.keys(), f'Périmètre {group} incorrect')
        for name, year in expected.items():
            verifier_entree(indexed[name], year)
            if group == 'sources':
                n = indexed[name].get('lignes_occitanie')
                exiger(type(n) is int and n > 0, f'Effectif source invalide : {name}')
    verifier_entree(m['mouvements'])
    exiger(m['mouvements'].get('fichier') == 'v_mvt_commune_2025.csv'
           and type(m['mouvements'].get('lignes_retenues')) is int
           and m['mouvements']['lignes_retenues'] > 0, 'Métadonnées mouvements invalides')
    archive_2024 = next(a for a in m['archives'] if a['millesime'] == 2024)
    source_2024 = next(s for s in m['sources'] if s['millesime'] == 2024)
    exiger(all(archive_2024[k] == source_2024[k] for k in ('sha256', 'octets')),
           'Métadonnées déclarées divergentes pour le CSV source 2024')


def verifier_compte(declare, calcule, contexte):
    exiger(type(declare) is int and declare == calcule, f'Effectif incompatible : {contexte}')


def controler_communes(rows, deps):
    index = indexer(rows, lambda r: r['COM'], contexte='communes')
    for code, row in index.items():
        exiger(all(row[k].strip() for k in SCHEMAS[COMMUNES[2024]]),
               f'Commune {code} : valeur obligatoire manquante')
        exiger(re.fullmatch('[0-9]{5}', code) and row['DEP'] in deps and code[:2] == row['DEP'],
               f'Commune {code} : code ou département incohérent')
        exiger((row['REG'], row['TYPECOM']) == ('76', 'COM'),
               f'Commune {code} : type ou région invalide')
    return index


def comparer(ancien, nouveau):
    communs = ancien.keys() & nouveau.keys()
    modifies = {c for c in communs if any(ancien[c][k] != nouveau[c][k] for k in ('LIBELLE', 'DEP'))}
    differences = {}
    for statut, codes in (('disparu', ancien.keys() - nouveau.keys()),
                          ('apparu', nouveau.keys() - ancien.keys()), ('attribut_modifie', modifies)):
        for code in codes:
            a, b = ancien.get(code, {}), nouveau.get(code, {})
            differences[code] = dict(COM=code, statut=statut,
                                     libelle_2024=a.get('LIBELLE', ''), libelle_2025=b.get('LIBELLE', ''),
                                     dep_2024=a.get('DEP', ''), dep_2025=b.get('DEP', ''))
    return communs, differences


def analyser_mouvements(rows, ancien, nouveau, differences):
    forward, backward = defaultdict(set), defaultdict(set)
    sans_type, eligibles = defaultdict(set), defaultdict(set)
    identites = set()
    for row in rows:
        exiger(all(value.strip() for value in row.values()), 'Champ mouvement vide')
        effect = date.fromisoformat(row['DATE_EFF'])
        exiger(effect.isoformat() == row['DATE_EFF'] and date(2024, 1, 1) < effect <= date(2025, 1, 1),
               f'Date de mouvement hors fenêtre : {effect}')
        exiger(re.fullmatch('[0-9]{2}', row['MOD']), 'Type de mouvement invalide')
        av, ap = [(row[f'TYPECOM_{s}'], row[f'COM_{s}']) for s in ('AV', 'AP')]
        exiger(all(t in TYPES and re.fullmatch('[0-9A-Z]{5}', c) for t, c in (av, ap)),
               f'Identité territoriale invalide : {av}, {ap}')
        exiger(any(c[:2] in OCCITANIE and re.fullmatch('[0-9]{5}', c) for _, c in (av, ap)),
               f'Mouvement hors Occitanie : {av}, {ap}')
        pivot = (row['DATE_EFF'], row['MOD'])
        edge = (pivot, av, ap)
        exiger(edge not in identites, f'Mouvement dupliqué : {edge}')
        identites.add(edge)
        forward[pivot, av].add(ap)
        backward[pivot, ap].add(av)
        sans_type[pivot, av[1]].add((av, ap))
        if av[0] == ap[0] == 'COM':
            eligibles[av[1]].add(ap[1])
    divergences = []
    for code, diff in sorted(differences.items()):
        status = diff['statut']
        concorde = (bool(eligibles.get(code, set()) & nouveau.keys())
                    if status == 'disparu' else
                    any(a in ancien and code in targets for a, targets in eligibles.items())
                    if status == 'apparu' else code in eligibles.get(code, ()))
        if not concorde:
            divergences.append(code)
    return {
        'relations': len(rows),
        'types': dict(sorted(Counter(f"{r['TYPECOM_AV']}→{r['TYPECOM_AP']}" for r in rows).items())),
        'un_a_un': sum(len(forward[p, a]) == len(backward[p, b]) == 1 for p, a, b in identites),
        'sources_un_a_plusieurs': sum(len(v) > 1 for v in forward.values()),
        'cibles_plusieurs_a_un': sum(len(v) > 1 for v in backward.values()),
        'cles_date_mod_code_a_risque': sum(len(v) > 1 for v in sans_type.values()),
        'lignes_supplementaires_si_un_fait_par_cle': sum(len(v) - 1 for v in sans_type.values()),
        'max_correspondances_code_sans_type': max(map(len, sans_type.values()), default=0),
        'codes_com_vers_plusieurs_cibles_com': sorted(c for c, v in eligibles.items() if len(v) > 1),
        'ecarts_annuels_sans_relation_com': divergences,
        'detail': rows,
    }


def verifier_originaux(manifest, directory):
    result = {}
    entries = {e['fichier']: e for e in manifest['archives'] + manifest['sources']}
    entries[manifest['mouvements']['fichier']] = manifest['mouvements']
    contents = {}
    for name in ARCHIVES:
        if directory is not None and (directory / name).is_file():
            contents[name] = (directory / name).read_bytes()
    zip_name = 'cog_ensemble_2025_csv.zip'
    if zip_name in contents and sha256(contents[zip_name]) == entries[zip_name]['sha256']:
        with zipfile.ZipFile(io.BytesIO(contents[zip_name])) as archive:
            for name in ('v_commune_2025.csv', 'v_departement_2025.csv', 'v_mvt_commune_2025.csv'):
                contents[name] = archive.read(name)
    for name, entry in sorted(entries.items()):
        raw = contents.get(name)
        digest = sha256(raw) if raw is not None else None
        status = 'NON_VERIFIE' if digest is None else (
            'CONFORME' if digest == entry['sha256'] and len(raw) == entry.get('octets', len(raw)) else 'ECHEC')
        result[name] = dict(statut=status, sha256_attendu=entry['sha256'], sha256_calcule=digest)
    return result


def lire_evenements(directory, year, entries):
    name = f'bdiff_occitanie_{year}.zip'
    raw = (directory / name).read_bytes()
    digest = sha256(raw)
    exiger(digest == entries[name]['sha256'] and len(raw) == entries[name]['octets'],
           f'Archive utilisée pour jointure non conforme : {name}')
    required = ['Année', 'Numéro', 'Département', 'Code INSEE', 'Date de première alerte']
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        content = archive.read('Incendies.csv').decode('utf-8-sig').splitlines(keepends=True)
    rows = lire_csv(''.join(content[2:]).encode('utf-8'), required, delimiter=';', strict_schema=False)
    indexer(rows, lambda row: (row['Année'], row['Numéro']), contexte='événements BDIFF')
    for row in rows:
        when = datetime.strptime(row['Date de première alerte'], '%Y-%m-%d %H:%M:%S').date()
        exiger(row['Année'] == str(year) and when.year == year, 'Événement hors millésime')
    return rows, digest


def raccorder_annuel(events, communes):
    """Le code source est conservé. Chaque événement reçoit exactement un statut."""
    index = defaultdict(list)
    for commune in communes:
        index[commune['COM']].append(commune)
    counts, anomalies = Counter(), []
    candidate_rows = 0
    for event in events:
        code = event['Code INSEE']
        candidates = index[code]
        candidate_rows += max(1, len(candidates))
        if len(candidates) > 1:
            status = 'ambigu'
        elif not candidates:
            status = 'absent'
        elif candidates[0]['DEP'] != event['Département']:
            status = 'conflit_departement'
        else:
            status = 'correspondance'
        counts[status] += 1
        if status != 'correspondance':
            anomalies.append(dict(code_source=code, departement=event['Département'], statut=status))
    return dict(avant=len(events), apres_diagnostic=sum(counts.values()),
                apres_jointure_externe_brute=candidate_rows,
                **{k: counts[k] for k in ('correspondance', 'absent', 'ambigu', 'conflit_departement')},
                anomalies=anomalies)


def qualifier(directory, originaux=None, bdiff=None):
    report = dict(script_sha256=sha256(Path(__file__).read_bytes()), erreurs=[])
    try:
        raw = (directory / 'manifest.json').read_bytes()
        report['manifeste_sha256'] = sha256(raw)
        manifest = lire_json(raw)
        verifier_manifeste(manifest)
        report['sorties'] = {}
        tables = {}
        for name, schema in SCHEMAS.items():
            raw = (directory / name).read_bytes()
            digest = sha256(raw)
            report['sorties'][name] = dict(sha256=digest, attendu=manifest['sorties_sha256'][name])
            exiger(digest == manifest['sorties_sha256'][name], f'Empreinte incorrecte : {name}')
            tables[name] = lire_csv(raw, schema)
        deps = indexer(tables[DEPARTEMENTS], lambda r: r['DEP'], contexte='départements')
        exiger(deps.keys() == OCCITANIE and all(
            r['REG'] == '76' and r['LIBELLE'].strip() and r['NCC'].strip() for r in deps.values()),
            'Périmètre ou attributs des départements invalides')
        report['departements'] = len(deps)
        communes = {}
        report['effectifs'] = {}
        sources = {s['fichier']: s for s in manifest['sources']}
        verifier_compte(sources['v_departement_2025.csv']['lignes_occitanie'], len(deps), DEPARTEMENTS)
        for year, name in COMMUNES.items():
            communes[year] = controler_communes(tables[name], deps)
            counts = dict(sorted(Counter(r['DEP'] for r in communes[year].values()).items()))
            exiger(counts.keys() == deps.keys(), f'Département absent en {year}')
            exiger(counts == manifest.get(f'communes_par_dep_{year}'), f'Effectifs départementaux incohérents en {year}')
            verifier_compte(sources[f'v_commune_{year}.csv']['lignes_occitanie'], len(communes[year]), year)
            report['effectifs'][str(year)] = dict(total=len(communes[year]), par_dep=counts)
        a, b = communes[2024], communes[2025]
        common, diffs = comparer(a, b)
        actual = indexer(tables[ECARTS], lambda r: r['COM'], contexte='écarts')
        exiger(diffs == actual, 'Fichier des écarts différent du recalcul')
        totals = Counter(row['statut'] for row in diffs.values())
        verifier_compte(manifest.get('codes_communs'), len(common), 'codes communs')
        exiger(dict(totals) == manifest.get('ecarts'), 'Effectifs des écarts incohérents')
        report['comparaison'] = dict(communs=len(common), **totals,
                                     changements_departement=sorted(c for c in common if a[c]['DEP'] != b[c]['DEP']),
                                     changements_libelle=sorted(c for c in common if a[c]['LIBELLE'] != b[c]['LIBELLE']),
                                     delta_par_dep={d: report['effectifs']['2025']['par_dep'][d]
                                                    - report['effectifs']['2024']['par_dep'][d] for d in sorted(deps)},
                                     detail=[diffs[c] for c in sorted(diffs)])
        report['mouvements'] = analyser_mouvements(tables[MOUVEMENTS], a, b, diffs)
        verifier_compte(manifest['mouvements']['lignes_retenues'], len(tables[MOUVEMENTS]), 'mouvements')
        exiger(not report['mouvements']['ecarts_annuels_sans_relation_com'],
               'Écarts annuels sans relation COM → COM')
        report['originaux'] = verifier_originaux(manifest, originaux)
        exiger(all(r['statut'] != 'ECHEC' for r in report['originaux'].values()), 'Original INSEE non conforme')
        if bdiff is not None:
            bdiff_manifest = (bdiff / 'manifest.json').read_bytes()
            entries = indexer(lire_json(bdiff_manifest)['extractions'], lambda r: r['fichier'], contexte='manifeste BDIFF')
            events_a, sha_a = lire_evenements(bdiff, 2024, entries)
            events_b, sha_b = lire_evenements(bdiff, 2025, entries)
            report['jointures_bdiff'] = {
                'sha256_manifeste': sha256(bdiff_manifest),
                'sha256_archives': {'2024': sha_a, '2025': sha_b},
                '2024_cog_2024': raccorder_annuel(events_a, a.values()),
                '2025_cog_2025': raccorder_annuel(events_b, b.values()),
                '2024_cog_2025': raccorder_annuel(events_a, b.values()),
                'validite_a_date': 'NON_VERIFIEE',
            }
            jointures = report['jointures_bdiff']
            for key in ('2024_cog_2024', '2025_cog_2025', '2024_cog_2025'):
                v = jointures[key]
                exiger(not (v['ambigu'] or v['conflit_departement']),
                       f'Ambiguïté ou conflit départemental de jointure : {key}')
            for key in ('2024_cog_2024', '2025_cog_2025'):
                exiger(not jointures[key]['absent'], f'Absence au raccord annuel attendu : {key}')
    except ERREURS_LECTURE as exc:
        report['erreurs'].append(str(exc))
    incomplet = bdiff is None or any(v['statut'] == 'NON_VERIFIE' for v in report.get('originaux', {}).values())
    code = 1 if report['erreurs'] else 2 if incomplet else 0
    report.update(code_sortie=code, statut=('SUCCES', 'ECHEC', 'INCOMPLET')[code])
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('lot', type=Path)
    parser.add_argument('--originaux', type=Path, help='Répertoire des deux téléchargements officiels')
    parser.add_argument('--bdiff', type=Path, help='Répertoire des deux ZIP BDIFF et de leur manifeste')
    args = parser.parse_args()
    report = qualifier(args.lot, args.originaux, args.bdiff)
    # Stabilise les octets du rapport, y compris si stdout est redirigé sous Windows.
    sys.stdout.buffer.write((json.dumps(report, ensure_ascii=True, indent=2, sort_keys=True) + '\n').encode('ascii'))
    return report['code_sortie']


if __name__ == '__main__':
    raise SystemExit(main())
