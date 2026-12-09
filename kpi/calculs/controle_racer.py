"""Contrôles du portefeuille RACER sur l'oracle météo seul (#59).
Météo-France, Archives MDF, Licence Ouverte 2.0. Ne qualifie pas MDF-10.
"""
import csv
from pathlib import Path
from fractions import Fraction
from hashlib import sha256
import json

root = Path(__file__).resolve().parents[2]
folder = root / "docs/sources/preuves"
path = folder / "oracle-q3-meteo-2024-2025.csv"
manifest = json.loads((folder / "manifest-q3-meteo-2024-2025.json").read_text(encoding="utf-8"))
assert sha256(path.read_bytes()).hexdigest() == manifest["sha256"]
fields = ["annee", "territoire", "horizon", "seuil", "jours_eligibles", "jours_surveillance"]
with path.open(newline="", encoding="utf-8") as handle:
    reader = csv.DictReader(handle)
    assert reader.fieldnames == fields
    rows = list(reader)
departments = ("09", "11", "12", "30", "31", "32", "34", "46", "48", "65", "66", "81", "82")
years = ("2024", "2025")
horizons = ("J+1", "J+2")
thresholds = ("2", "3", "4")
expected = {(y,d,h,s) for y in years for d in (*departments, "Occitanie") for h in horizons for s in thresholds}
values = {(r["annee"],r["territoire"],r["horizon"],r["seuil"]):(int(r["jours_eligibles"]),int(r["jours_surveillance"])) for r in rows}
assert len(rows) == len(values) == len(expected) == 168
assert set(values) == expected
assert all(0 <= a <= n for n,a in values.values())
for y in years:
    for d in (*departments, "Occitanie"):
        for h in horizons:
            group = [values[y,d,h,s] for s in thresholds]
            assert len({n for n,_ in group}) == 1
            assert group[0][1] >= group[1][1] >= group[2][1]
    for h in horizons:
        for s in thresholds:
            assert values[y,"Occitanie",h,s] == tuple(sum(values[y,d,h,s][i] for d in departments) for i in (0,1))
            assert values[y,"31",h,s][0] == 119
assert [values["2024","31","J+1",s][1] for s in ("2","3")] == [16,1]
assert [values["2025","31","J+1",s][1] for s in ("2","3")] == [51,10]
assert [values["2024","31","J+2",s][1] for s in ("2","3")] == [12,1]
assert [values["2025","31","J+2",s][1] for s in ("2","3")] == [47,10]
delta = 100 * (Fraction(10,119) - Fraction(1,119))
print(f"PASS : 168 clés, bornes, monotonie, agrégats régionaux, 119 jours 31 ; Q4 écart {float(delta):.2f} points. MDF-10 reste ouvert.")
