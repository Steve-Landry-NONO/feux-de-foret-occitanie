"""Qualification locale des communes du 31. Aucun chargement DW.
Usage: python qualify_geo.py communes.geojson surfaces.csv --output rapport.json
Les entrées doivent être acquises et autorisées séparément.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from shapely.geometry import shape
from shapely.ops import transform, unary_union
from pyproj import Transformer

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def qualify(geo, forest):
    data = json.loads(geo.read_text(encoding="utf-8-sig"))
    if data.get("type") != "FeatureCollection":
        raise ValueError("FeatureCollection attendue")
    if data.get("crs"):
        raise ValueError("CRS explicite inattendu : convertir en GeoJSON WGS84")
    with forest.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    expected = [r["code_insee"] for r in rows]
    errors = []
    if len(expected) != 586 or len(set(expected)) != 586:
        errors.append("Référentiel forestier : cardinalité/ unicité inattendue")
    codes, projected, deltas = [], [], []
    project = Transformer.from_crs("EPSG:4326", "EPSG:2154", always_xy=True).transform
    refs = {r["code_insee"]: r for r in rows}
    for feature in data["features"]:
        code = str(feature.get("properties", {}).get("code", ""))
        codes.append(code)
        try:
            g = shape(feature["geometry"])
            if g.geom_type not in ("Polygon", "MultiPolygon") or g.is_empty or not g.is_valid:
                raise ValueError("géométrie vide, invalide ou non polygonale")
            x1,y1,x2,y2 = g.bounds
            if not (-1 < x1 <= x2 < 4 and 42 < y1 <= y2 < 45):
                raise ValueError("emprise hors enveloppe de contrôle du 31")
            pg = transform(project, g)
            if not pg.is_valid or pg.area <= 0:
                raise ValueError("projection invalide")
            projected.append(pg)
            if code in refs:
                ref = float(refs[code]["surface_commune_m2"])
                if ref <= 0:
                    raise ValueError("surface de référence non positive")
                deltas.append({"code":code,"area_m2":pg.area,"reference_m2":ref,
                               "relative_difference":(pg.area-ref)/ref})
        except (ValueError, KeyError, TypeError) as exc:
            errors.append(f"{code}: {exc}")
    missing = sorted(set(expected)-set(codes))
    extra = sorted(set(codes)-set(expected))
    if missing or extra or len(codes)!=586 or len(set(codes))!=len(codes):
        errors.append("Codes ou cardinalité non conformes")
    if any(len(c)!=5 or not c.isdigit() or not c.startswith("31") for c in codes+expected):
        errors.append("Code INSEE invalide")
    overlap = max(0, sum(g.area for g in projected)-unary_union(projected).area) if projected else None
    return {"status":"FAIL" if errors else "PASS_STRUCTURE_ONLY",
            "geo_sha256":digest(geo),"forest_sha256":digest(forest),
            "count":len(codes),"unique":len(set(codes)),
            "missing":missing,"extra":extra,"errors":errors,
            "projected_count":len(projected),"overlap_m2":overlap,
            "area_comparisons":deltas,
            "limits":"Chevauchement et écarts de surfaces à interpréter; aucune équivalence de millésime ni licence validée."}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("geo",type=Path)
    parser.add_argument("forest",type=Path)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    report=qualify(args.geo,args.forest)
    args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(report["status"],report["count"],"communes")
    return int(report["status"]=="FAIL")

if __name__=="__main__":
    raise SystemExit(main())
