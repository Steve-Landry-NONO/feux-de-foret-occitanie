"""Comparer les compteurs météo Q3 2025 et vérifier les valeurs inconnues."""
import argparse
import csv
from pathlib import Path


def verifier(fichier_sql, fichier_historique):
    with fichier_historique.open(encoding='utf-8-sig', newline='') as stream:
        historique = {}
        for row in csv.DictReader(stream):
            if row['annee'] != '2025':
                continue
            key = tuple(row[name] for name in ('annee', 'territoire', 'horizon', 'seuil'))
            if key in historique:
                raise ValueError(f'Clé historique dupliquée : {key}')
            historique[key] = (row['jours_eligibles'], row['jours_surveillance'])

    observations = {}
    for line in fichier_sql.read_text(encoding='utf-8').splitlines():
        if not line.startswith('2025|'):
            continue
        row = line.split('|')
        if len(row) != 10:
            raise ValueError(f'Ligne SQL mal formée : {line}')
        key = tuple(row[:4])
        if key in observations:
            raise ValueError(f'Clé SQL dupliquée : {key}')
        observations[key] = tuple(row[4:6])
        if row[6:] != ['0', '', '', '']:
            raise ValueError(f'Couverture ou valeurs feu inattendues : {key}')
    if len(historique) != 84 or observations != historique:
        raise ValueError('Les 84 clés et compteurs Q3 attendus ne concordent pas')
    return len(observations)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('observations_sql', type=Path)
    parser.add_argument('historique_csv', type=Path)
    args = parser.parse_args()
    try:
        count = verifier(args.observations_sql, args.historique_csv)
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(1, f'{exc}\n')
    print(f'{count} lignes Q3 concordantes, champs liés aux feux inconnus.')
