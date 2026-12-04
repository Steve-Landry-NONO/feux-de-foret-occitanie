"""Calculer le pilote Haute-Garonne à partir des réponses WFS archivées."""
import csv
import io
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

import shapely
from shapely.geometry import shape
from shapely.strtree import STRtree


if __package__:
    from .collecter_cog_insee import publish_batch
else:
    from collecter_cog_insee import publish_batch

TABLE = "surfaces_forestieres_haute_garonne.csv"


def publish(output, data, manifest):
    publish_batch(output, {TABLE: data}, manifest,
                  digests=lambda document: {TABLE: document["sortie_sha256"]})


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_features(raw, metadata, prefix):
    rows = []
    for page in metadata["pages"]:
        if page["file"].startswith(prefix + "-"):
            path = raw / page["file"]
            if sha(path) != page["sha256"]:
                raise ValueError(f"Empreinte invalide : {path}")
            reply = json.loads(path.read_bytes())
            if not reply["crs"]["properties"]["name"].endswith("::2154"):
                raise ValueError(f"Projection inattendue : {path}")
            if len(reply["features"]) != page["count"]:
                raise ValueError(f"Effectif invalide : {path}")
            rows.extend(reply["features"])
    return rows


def polygons(geometry):
    if geometry.geom_type == "Polygon":
        return [geometry]
    if geometry.geom_type in {"GeometryCollection", "MultiPolygon"}:
        return [part for item in geometry.geoms for part in polygons(item)]
    return []


def validated_geometry(feature, stats, prefix):
    geometry = shape(feature["geometry"])
    if not geometry.is_valid:
        stats[f"{prefix}_invalides_reparees"] += 1
        geometry = shapely.union_all(polygons(shapely.make_valid(geometry)))
    if geometry.is_empty or geometry.geom_type not in {"Polygon", "MultiPolygon"}:
        raise ValueError(f"Géométrie sans surface : {feature['id']}")
    return geometry


def clipped_areas(index, commune):
    clips = shapely.intersection(index.geometries.take(index.query(commune, predicate="intersects")), commune)
    unique_area = float(shapely.area(shapely.union_all(clips)))
    if not 0 <= unique_area <= commune.area + 1e-5:
        raise ValueError("Surface hors bornes")
    raw_sum = float(shapely.area(clips).sum())
    return unique_area, raw_sum


def main(raw, cog, output):
    metadata = json.loads((raw / "pages.json").read_bytes())
    forest = read_features(raw, metadata, "foret")
    communes = read_features(raw, metadata, "communes")
    forest_ids = [f["properties"]["id"] for f in forest]
    boundaries = {f["properties"]["code_insee"]: f for f in communes}
    with cog.open(encoding="utf-8", newline="") as stream:
        codes = {row["COM"]: row["LIBELLE"] for row in csv.DictReader(stream) if row["DEP"] == "31"}
    if (len(forest_ids) != 18310 or len(set(forest_ids)) != 18310
            or len(communes) != 586 or len(boundaries) != 586 or set(boundaries) != set(codes)):
        raise ValueError("Pagination, identifiants ou couverture COG non réconciliés")
    forest_stats = Counter((f["properties"]["millesime"], f["properties"]["nature"], f["properties"]["usage"]) for f in forest)
    if {key[0] for key in forest_stats} != {2022}:
        raise ValueError("Millésime forestier inattendu")
    stats = Counter()
    forest_shapes = [validated_geometry(f, stats, "foret") for f in forest]
    index = STRtree(forest_shapes)
    rows = []
    commune_shapes = []
    areas = []
    unrounded_surfaces = []
    for code, f in sorted(boundaries.items()):
        commune = validated_geometry(f, stats, "communes")
        commune_shapes.append(commune)
        unique_area, raw_sum = clipped_areas(index, commune)
        stats["chevauchement_foret_m2"] += max(0.0, raw_sum - unique_area)
        areas.append(commune.area)
        unrounded_surfaces.append(unique_area)
        rows.append((code, codes[code], "31", 2025, 2022, f"{commune.area:.2f}", f"{unique_area:.2f}"))
    territory = shapely.union_all(commune_shapes)
    forest_extent = shapely.union_all(forest_shapes)
    inside = forest_extent.intersection(territory).area
    total = sum(unrounded_surfaces)
    if abs(total - inside) > 1:
        raise ValueError("Les surfaces communales et la surface sur l'union des communes divergent de plus de 1 m²")
    stream = io.StringIO(newline="")
    writer=csv.writer(stream,lineterminator="\n")
    writer.writerow(["code_insee","commune","departement","cog_millesime","orthophoto_millesime","surface_commune_m2","surface_masque_foret_m2"])
    writer.writerows(rows)
    data = stream.getvalue().encode("utf-8")
    metadata.update({
        "cog_sha256":sha(cog),"shapely":shapely.__version__,"geos":shapely.geos_version_string,
        "crs":"EPSG:2154","couverture_communes":{"attendues":586,"restituees":len(rows),"codes_hors_cog":0},
        "classes":[{"millesime":key[0],"nature":key[1],"usage":key[2],"entites":count} for key,count in sorted(forest_stats.items(),key=str)],
        "controles":{**stats,"somme_m2":total,"union_m2":inside,"foret_hors_union_communes_m2":max(0.0,forest_extent.area-inside),
                     "chevauchement_limites_m2":max(0.0,sum(areas)-territory.area),
                     "communes_surface_masque_nulle":sum(s==0 for s in unrounded_surfaces)},
        "sortie_sha256":hashlib.sha256(data).hexdigest(),
    })
    publish(output, data, metadata)
    print(json.dumps({k:v for k,v in metadata.items() if k!="pages"},ensure_ascii=False,indent=2))


if __name__=="__main__":
    main(*(Path(x) for x in sys.argv[1:]))
