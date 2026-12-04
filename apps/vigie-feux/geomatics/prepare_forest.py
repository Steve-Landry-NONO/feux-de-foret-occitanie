"""Préparer un jeu forestier candidat local, sans publier les sources.
Usage: python geomatics/prepare_forest.py
"""
import csv, json, hashlib, math
from pathlib import Path
from collections import Counter
ROOT=Path("geomatics/work")
GEO_HASH="eb08afda2dcad607e2af7d612e48e270c634484a6949c0119c9d2c13f0a86d07"
CSV_HASH="6c7773c04b40fbb271f644857c55d9ee19192c60dd2bebc6f3bdf2bc582a0f00"
def check(ok,msg):
    if not ok: raise ValueError(msg)
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def prepare():
    geo, csvfile=ROOT/"communes31.geojson", ROOT/"surfaces.csv"
    check(digest(geo)==GEO_HASH,"GeoJSON différent du candidat audité")
    check(digest(csvfile)==CSV_HASH,"CSV différent du candidat audité")
    report=json.loads((ROOT/"rapport.json").read_text())
    check(report["status"]=="PASS_STRUCTURE_ONLY" and not report["errors"] and report["geo_sha256"]==GEO_HASH and report["forest_sha256"]==CSV_HASH,"Rapport non concordant")
    features=json.loads(geo.read_text())["features"]
    codes=[f["properties"]["code"] for f in features]
    with csvfile.open(encoding="utf-8-sig",newline="") as f: rows=list(csv.DictReader(f))
    check(len(codes)==len(set(codes))==len(rows)==586,"Cardinalité")
    check(Counter(codes)==Counter(r["code_insee"] for r in rows),"Jointure non bijective")
    out={}
    for r in rows:
        c=r["code_insee"]; a=float(r["surface_commune_m2"]); f=float(r["surface_masque_foret_m2"])
        check(c.startswith("31") and len(c)==5 and c.isdigit() and r["departement"]=="31" and r["cog_millesime"]=="2025" and r["orthophoto_millesime"]=="2022","Grain invalide")
        check(math.isfinite(a) and math.isfinite(f) and 0<=f<=a and a>0,"Surface invalide")
        out[c]={"name":r["commune"],"areaHa":a/10000,"forestHa":f/10000,"pct":100*f/a}
    total=sum(x["areaHa"] for x in out.values()); forest=sum(x["forestHa"] for x in out.values())
    result={"status":"CANDIDAT_NON_QUALIFIE","sourceCommit":"6442c4376f5d7d6de84a8ec40d321e5aac137b00","geoSha256":GEO_HASH,"csvSha256":CSV_HASH,"cog":2025,"mask":2022,"totalHa":total,"forestHa":forest,"pct":100*forest/total,"communes":out}
    (ROOT/"forest-candidate.json").write_text(json.dumps(result,ensure_ascii=False),encoding="utf-8")
    print("CANDIDAT",len(out),total,forest,result["pct"])
if __name__=="__main__": prepare()
