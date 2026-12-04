"""Comparer les 168 compteurs Q3 historiques 2024–2025 et qualifier les 84 clés 2026.

Entrées :
- observations SQL de scripts/recette/qua-final-observations.sql (psql -At -F '|')
- CSV historique contenant annee, territoire, horizon, seuil,
  jours_eligibles et jours_surveillance.

2026 est qualifié en présence et cohérence des 84 clés ; aucune référence historique
2026 n'est supposée.
"""
import argparse
import csv
from pathlib import Path

TERRITOIRES = {"09", "11", "12", "30", "31", "32", "34", "46", "48", "65", "66", "81", "82", "Occitanie"}
HORIZONS = {"J+1", "J+2"}
SEUILS = {"2", "3", "4"}
ANNEES_HISTORIQUES = {"2024", "2025"}
ANNEE_EXTENSION = "2026"


def _cles_attendues(annees):
    return {
        (annee, territoire, horizon, seuil)
        for annee in annees
        for territoire in TERRITOIRES
        for horizon in HORIZONS
        for seuil in SEUILS
    }


def verifier(observations_sql: Path, historique_csv: Path):
    historique = {}
    with historique_csv.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            annee = row["annee"]
            if annee not in ANNEES_HISTORIQUES:
                continue
            key = tuple(row[name] for name in ("annee", "territoire", "horizon", "seuil"))
            if key in historique:
                raise ValueError(f"Clé historique dupliquée : {key}")
            historique[key] = (int(row["jours_eligibles"]), int(row["jours_surveillance"]))

    if set(historique) != _cles_attendues(ANNEES_HISTORIQUES):
        raise ValueError(f"Le CSV historique doit contenir exactement 168 clés 2024–2025 ; reçu={len(historique)}")

    observations = {}
    for line in observations_sql.read_text(encoding="utf-8").splitlines():
        if not line:
            continue
        row = line.split("|")
        if row[0] not in ANNEES_HISTORIQUES | {ANNEE_EXTENSION}:
            continue
        if len(row) != 10:
            raise ValueError(f"Ligne SQL Q3 mal formée : {line}")
        key = tuple(row[:4])
        if key in observations:
            raise ValueError(f"Clé SQL dupliquée : {key}")
        try:
            eligible, surveillance = int(row[4]), int(row[5])
            if eligible <= 0 or surveillance < 0 or surveillance > eligible:
                raise ValueError("compteurs Q3 incohérents")
        except ValueError as exc:
            raise ValueError(f"Compteurs Q3 invalides pour {key}: {exc}") from None

        # Sans couverture BDIFF, le zéro n'est pas imputé : seuls les compteurs
        # Q3 météo sont numériques ; les dénominateurs et ventilations feu restent vides.
        if row[6:] != ["0", "", "", ""]:
            raise ValueError(f"Une valeur feu a été imputée hors couverture BDIFF pour {key}: {row[6:]}")
        observations[key] = (eligible, surveillance)

    expected_all = _cles_attendues(ANNEES_HISTORIQUES | {ANNEE_EXTENSION})
    if set(observations) != expected_all:
        missing = sorted(expected_all - set(observations))
        extra = sorted(set(observations) - expected_all)
        raise ValueError(f"Le SQL doit contenir 252 clés (168 historiques + 84 en 2026) ; "
                         f"reçu={len(observations)}, manquantes={missing[:3]}, supplémentaires={extra[:3]}")

    mismatches = {
        key: (historique[key], observations[key])
        for key in historique
        if historique[key] != observations[key]
    }
    if mismatches:
        raise ValueError(f"Compteurs Q3 historiques divergents ({len(mismatches)}): {list(mismatches.items())[:5]}")

    return {
        "historical_keys_matched": len(historique),
        "extension_2026_keys_present": sum(1 for key in observations if key[0] == ANNEE_EXTENSION),
        "total_sql_keys": len(observations),
        "bdiff_coverage_absent": True,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("observations_sql", type=Path)
    parser.add_argument("historique_csv", type=Path)
    args = parser.parse_args()
    try:
        result = verifier(args.observations_sql, args.historique_csv)
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(1, f"{exc}\n")
    print("168 compteurs Q3 historiques concordants ; 84 clés Q3 2026 présentes ; "
          "252 combinaisons SQL ; couverture BDIFF absente (Q2/ventilation feu NULL).")
