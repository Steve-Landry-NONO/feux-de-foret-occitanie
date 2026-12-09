"""Chargement complet COG + météo sur une même base PostgreSQL, puis rejeu (ETL-FINAL-02, #39).

Usage, sur une base JETABLE déjà migrée (migrations de la PR #44, aucun DDL ici) :
    DATABASE_URL=postgresql://... python scripts/recette/chargement_complet.py \
        --mdf DOSSIER_ARCHIVES_MDF --travail DOSSIER_VIDE

Enchaîne couche brute, Staging et chargeurs (les mêmes scripts qu'en usage normal), charge deux fois
et compare le résultat aux critères de sortie. Code de sortie 0 seulement si tous sont atteints.
"""
import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))

from scripts import charger_cog_postgresql as cog  # noqa: E402
from scripts import charger_postgresql as mdf  # noqa: E402
from scripts import consolider_cog, consolider_meteo, ingerer_brut  # noqa: E402

CRITERES = {"previsions": 9646, "communes_2024": 4453, "communes_2025": 4446, "mouvements": 26,
            "attestations": 2, "lots_cog": ["APPLIED"], "journaux": {"RECONCILED": 8}, "references_mdf": 3}
TABLES_SCELLEES = ("stg.mdf_prevision", "stg.cog_commune_snapshot", "stg.cog_commune_movement",
                   "dw.f_prevision_danger", "dw.dim_commune", "dw.ref_commune_movement", "dw.dim_departement",
                   "dw.dim_extraction", "dw.dim_extraction_reference", "dw.f_source_coverage",
                   "infra.cog_artifact_validation", "infra.load_journal", "infra.load_lot",
                   "infra.load_lot_artifact")


def ecarts_aux_criteres(observe):
    """Liste des critères non atteints (vide si le chargement et le rejeu sont conformes)."""
    ecarts = [f"{cle} : {observe['comptes'].get(cle)!r} au lieu de {attendu!r}"
              for cle, attendu in CRITERES.items() if observe["comptes"].get(cle) != attendu]
    for passage, statut_cog, statut_mdf in (("premier_passage", "APPLIQUE", "CHARGE"),
                                            ("rejeu", "DEJA_APPLIQUE", "DEJA_CHARGE")):
        obtenu = observe[passage]
        if obtenu["cog"] != statut_cog or obtenu["mdf"] != [statut_mdf] * 3:
            ecarts.append(f"{passage} : statuts {obtenu} au lieu de {statut_cog} et 3 x {statut_mdf}")
    if not observe["rejeu_sans_ecriture"]:
        ecarts.append("rejeu : le contenu de la base a changé")
    return ecarts


def preparer(dossier_mdf, dossier_cog, travail):
    """Couche brute puis Staging des deux sources ; renvoie (staging_cog, staging_mdf)."""
    zone, staging_cog, staging_mdf = travail / "brut", travail / "staging_cog", travail / "staging_mdf"
    manifeste_cog, manifeste_mdf = dossier_cog / "manifest.json", dossier_mdf / "manifest.json"
    lots = (("insee_cog", manifeste_cog, sorted(dossier_cog.glob("*.csv"))),
            ("meteo_des_forets", manifeste_mdf, sorted(dossier_mdf.glob("mdf_*.csv.gz"))))
    for source, manifeste, fichiers in lots:
        code = ingerer_brut.main([*map(str, fichiers), "--source", source, "--manifeste", str(manifeste),
                                  "--zone", str(zone)])
        if code:
            raise SystemExit(f"couche brute {source} : code {code}")
    resultat = consolider_cog.consolider(manifeste_cog, staging_cog, zone)
    if resultat["statut"] == "ECHEC":
        raise SystemExit(f"Staging COG refusé : {resultat['motifs']}")
    archives = sorted(zone.glob("meteo_des_forets/*/mdf_*.csv.gz"))
    code = consolider_meteo.main([*map(str, archives), "--zone-brute", str(zone), "--manifeste", str(manifeste_mdf),
                                  "--sortie", str(staging_mdf)])
    if code:
        raise SystemExit(f"Staging météo : code {code}")
    return staging_cog, staging_mdf


def photographier(dsn):
    """Empreinte du contenu de chaque table : un rejeu ne doit rien changer."""
    psycopg2 = mdf._psycopg()
    with psycopg2.connect(dsn) as connexion, connexion.cursor() as cur:
        empreintes = {}
        for table in TABLES_SCELLEES:
            cur.execute(f"SELECT t::text FROM {table} t ORDER BY 1")
            empreintes[table] = hashlib.sha256("\n".join(r[0] for r in cur.fetchall()).encode()).hexdigest()
    return empreintes


def compter(dsn):
    psycopg2 = mdf._psycopg()
    with psycopg2.connect(dsn) as connexion, connexion.cursor() as cur:
        def lire(requete):
            cur.execute(requete)
            return cur.fetchall()
        un = lambda requete: lire(requete)[0][0]  # noqa: E731
        return {
            "previsions": un("SELECT count(*) FROM dw.f_prevision_danger"),
            "communes_2024": un("SELECT count(*) FROM dw.dim_commune WHERE millesime_cog = 2024"),
            "communes_2025": un("SELECT count(*) FROM dw.dim_commune WHERE millesime_cog = 2025"),
            "mouvements": un("SELECT count(*) FROM dw.ref_commune_movement"),
            "attestations": un("SELECT count(*) FROM infra.cog_artifact_validation"),
            "lots_cog": [r[0] for r in lire("SELECT status FROM infra.load_lot ORDER BY load_lot_sk")],
            "journaux": dict(lire("SELECT status, count(*) FROM infra.load_journal GROUP BY 1")),
            "references_mdf": un("SELECT count(*) FROM dw.dim_extraction_reference"),
        }


def charger_les_deux(staging_cog, staging_mdf, referentiel, dsn):
    rapport_cog = cog.charger(staging_cog, dsn)
    rapport_mdf = mdf.charger(staging_mdf, dsn, referentiel, promouvoir=True)
    return ({"cog": rapport_cog["statut"], "mdf": [e["statut"] for e in rapport_mdf["extractions"]]},
            {"cog": rapport_cog, "mdf": rapport_mdf})


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--mdf", type=Path, required=True, help="dossier des trois archives MDF et de manifest.json")
    p.add_argument("--cog", type=Path, default=RACINE / "datasets/public/insee_cog_2025")
    p.add_argument("--referentiel", type=Path,
                   default=RACINE / "datasets/public/validite_departements_mdf/departements_mdf_2024_2026.json")
    p.add_argument("--travail", type=Path, required=True, help="dossier de travail (couche brute et Staging)")
    a = p.parse_args(argv)
    dsn = os.environ.get("DATABASE_URL")
    if not dsn:
        print("DATABASE_URL doit être défini.", file=sys.stderr)
        return 1
    staging_cog, staging_mdf = preparer(a.mdf, a.cog, a.travail)
    referentiel = mdf.lire_referentiel(a.referentiel)
    premier, detail_premier = charger_les_deux(staging_cog, staging_mdf, referentiel, dsn)
    avant = photographier(dsn)
    rejeu, detail_rejeu = charger_les_deux(staging_cog, staging_mdf, referentiel, dsn)
    observe = {"premier_passage": premier, "rejeu": rejeu, "comptes": compter(dsn),
               "rejeu_sans_ecriture": photographier(dsn) == avant}
    ecarts = ecarts_aux_criteres(observe)
    rapport = {**observe, "criteres_non_atteints": ecarts}
    if ecarts:
        rapport["detail"] = {"premier_passage": detail_premier, "rejeu": detail_rejeu}
    print(json.dumps(rapport, ensure_ascii=False, indent=2, default=str))
    return 1 if ecarts else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
