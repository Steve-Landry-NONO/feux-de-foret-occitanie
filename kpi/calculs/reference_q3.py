"""Référence Q3 météo 2024–2025 : calcul reproductible sur l'oracle nettoyé #59.
Ne mesure ni la doctrine réelle ni les coûts ni la couverture feu.
Météo-France, Archives MDF, Licence Ouverte 2.0 ; manifeste adjacent.
"""
import csv
from pathlib import Path
from fractions import Fraction

root = Path(__file__).resolve().parents[2]
with (root / "docs/sources/preuves/oracle-q3-meteo-2024-2025.csv").open(newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
for year in ("2024", "2025"):
    selected = [r for r in rows if r["annee"] == year and r["territoire"] == "31" and r["horizon"] == "J+1" and r["seuil"] in ("2", "3")]
    assert len(selected) == 2 and {r["seuil"] for r in selected} == {"2", "3"}
    values = {r["seuil"]: (int(r["jours_eligibles"]), int(r["jours_surveillance"])) for r in selected}
    n, baseline = values["2"]
    n3, alternative = values["3"]
    assert n == n3 == 119 and 0 <= alternative <= baseline <= n
    reduction = Fraction(baseline-alternative, baseline) if baseline else None
    print(year, n, baseline, alternative, f"baseline={100*baseline/n:.2f}%", f"alternative={100*alternative/n:.2f}%", f"reduction={100*float(reduction):.2f}%" if reduction is not None else "reduction=NA", f"cible_max={baseline//2}")

# R1/R2 : critères analytiques complémentaires, non cibles opérationnelles.
for territory, horizon, expected_n in (("31", "J+2", 119), ("Occitanie", "J+1", 1547)):
    for year in ("2024", "2025"):
        selected = [r for r in rows if r["annee"] == year and r["territoire"] == territory and r["horizon"] == horizon and r["seuil"] in ("2", "3")]
        assert len(selected) == 2 and {r["seuil"] for r in selected} == {"2", "3"}
        values = {r["seuil"]: (int(r["jours_eligibles"]), int(r["jours_surveillance"])) for r in selected}
        n, baseline = values["2"]
        n3, alternative = values["3"]
        assert n == n3 == expected_n and 0 <= alternative <= baseline <= n
        reduction = Fraction(baseline-alternative, baseline) if baseline else None
        print(territory, horizon, year, n, baseline, alternative, f"reduction={100*float(reduction):.2f}%" if reduction is not None else "reduction=NA")
