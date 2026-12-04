"""Charger le Staging COG INSEE dans l'entrepôt PostgreSQL de Ludovic (tickets #38, #39).

Usage :
    DATABASE_URL=postgresql://... python scripts/charger_cog_postgresql.py data/processed/insee_cog

Le chargeur n'écrit AUCUN DDL : il utilise les migrations 011 et 013 de la PR #44
(stg.cog_commune_snapshot, stg.cog_commune_movement, dw.dim_commune, dw.ref_commune_movement,
infra.begin_lot, register_lot_artifact, finish_lot, mark_lot_applied, dw.apply_commune_*).
Il ne lit que les tables et le manifeste produits par consolider_cog.py.

Le LOT COG est l'unité logique : les cinq sorties du manifeste (communes 2024, communes 2025,
départements 2025, mouvements, écarts) sont enregistrées, conformes et identiques en SHA-256
avant toute application ; les snapshots 2024 puis 2025 et les mouvements sont appliqués dans UNE
SEULE transaction, réconciliés cible par cible, puis le lot passe à APPLIED. Une erreur sur l'une
des cibles annule les trois. Les artefacts départements et écarts sont contrôlés (SHA, effectifs)
mais ne sont pas chargés dans le DW (arbitrage de la PR #44).

Étapes :
  1. Vérification du lot Staging avant toute connexion (empreintes, colonnes, payloads, cinq
     sorties attendues, collecte).
  2. Transaction d'identité (validée seule) : DIM_SOURCE, DIM_EXTRACTION des trois extractions.
  3. Transaction de lot : verrou, begin_lot, cinq artefacts, finish_lot, puis par cible
     begin_load, insertion staging, recomparaison du contenu, fonction d'application,
     finish_load (réconciliation), enfin mark_lot_applied.
  4. Échec : rollback complet, puis infra.record_load_failure dans une transaction séparée.
Un lot déjà APPLIED n'est pas réécrit, mais son contenu est recomparé au staging en base : une
différence bloque (jamais ignorée, jamais mise à jour).

Codes de sortie : 0 lot appliqué ou déjà appliqué ; 1 refus ou échec.
"""
import argparse
import csv
import hashlib
import io
import json
import os
import sys
from datetime import date, datetime
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
if str(RACINE) not in sys.path:  # permet « python scripts/charger_cog_postgresql.py » depuis n'importe où
    sys.path.insert(0, str(RACINE))

from scripts.charger_postgresql import (ConflitDeContenu, ErreurChargement, LotInvalide,  # noqa: E402
                                        Reconciliation, _psycopg)
from scripts.consolider_cog import COLONNES, MANIFESTE, OCCITANIE, TABLES  # noqa: E402
from scripts.consolider_meteo import empreinte_payload, payload_canonique  # noqa: E402
from scripts.ingerer_brut import decrire_erreur, lire_json  # noqa: E402

SOURCE_LOT = "COG_INSEE_OCCITANIE"
SOURCE_COMMUNES = "COG_INSEE_OCCITANIE_COMMUNES"
SOURCE_MOUVEMENTS = "COG_INSEE_OCCITANIE_MOUVEMENTS"
PARSER_VERSION = "cog-staging-1/charger-1"
VERSION_SCOPE = 1
ARTEFACTS = ("occitanie_communes_2024.csv", "occitanie_communes_2025.csv", "occitanie_departements_2025.csv",
             "mouvements_communes_2024_2025.csv", "ecarts_communes_2024_2025.csv")
# (artefact, source DW, millésime de l'extraction, cible du journal) dans l'ordre d'application
CIBLES = (("occitanie_communes_2024.csv", SOURCE_COMMUNES, 2024, "dw.dim_commune"),
          ("occitanie_communes_2025.csv", SOURCE_COMMUNES, 2025, "dw.dim_commune"),
          ("mouvements_communes_2024_2025.csv", SOURCE_MOUVEMENTS, 2025, "dw.ref_commune_movement"))


class LotAppliqueDifferent(ConflitDeContenu):
    pass


def scope_hash(source_code):
    """SHA-256 du périmètre canonique versionné d'une source COG (13 départements, région 76, COM)."""
    perimetre = {"version": VERSION_SCOPE, "source_code": source_code, "departements": sorted(OCCITANIE),
                 "region": "76", "filtre_metier": "TYPECOM=COM (snapshots) ; mouvements dont une extrémité "
                 "est une commune du périmètre", "couverture": "snapshots au 1er janvier 2024 et 2025"}
    return hashlib.sha256(payload_canonique(perimetre).encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------------------------
# Lecture et vérification du lot (aucun accès base)
# ---------------------------------------------------------------------------------------------

def lire_lot(dossier):
    """Lot COG vérifié : {manifeste, communes: {2024: [...], 2025: [...]}, mouvements: [...], ...}."""
    dossier = Path(dossier)
    try:
        manifeste = lire_json((dossier / MANIFESTE).read_text(encoding="utf-8"))
        octets = {t: (dossier / t).read_bytes() for t in TABLES}
    except (OSError, ValueError, UnicodeDecodeError) as exc:
        raise LotInvalide(f"lot COG illisible : {decrire_erreur(exc)}") from None
    if not isinstance(manifeste, dict):
        raise LotInvalide("manifeste COG : objet JSON attendu")
    attendues = manifeste.get("sha256_sorties")
    if not isinstance(attendues, dict) or set(attendues) != set(TABLES):
        raise LotInvalide("manifeste COG : sha256_sorties incomplet")
    for table, contenu in octets.items():
        if hashlib.sha256(contenu).hexdigest() != attendues[table]:
            raise LotInvalide(f"{table} ne correspond pas à l'empreinte du manifeste (lot incohérent)")
    sources = manifeste.get("sources")
    if not isinstance(sources, dict) or sorted(sources) != sorted(ARTEFACTS):
        raise LotInvalide("manifeste COG : les cinq sorties attendues (communes 2024 et 2025, départements "
                          "2025, mouvements, écarts) sont requises, sans autre fichier")
    entrees = {e.get("fichier"): e for e in manifeste.get("entrees", []) if isinstance(e, dict)}
    if set(entrees) != set(ARTEFACTS) or any(entrees[n].get("sha256") != sources[n] for n in ARTEFACTS):
        raise LotInvalide("manifeste COG : entrées incohérentes avec les sources")
    collecte = (manifeste.get("collecte") or {}).get("date_collecte_utc")
    try:
        if datetime.fromisoformat(str(collecte).replace("Z", "+00:00")).tzinfo is None:
            raise ValueError
    except ValueError:
        raise LotInvalide("manifeste COG : date de collecte absente ou invalide (extracted_at requis)") from None
    if not isinstance(manifeste.get("sha256_manifeste_source"), str) or len(manifeste["sha256_manifeste_source"]) != 64:
        raise LotInvalide("manifeste COG : empreinte du manifeste source absente")

    tables = {}
    for table, contenu in octets.items():
        lecteur = csv.DictReader(io.StringIO(contenu.decode("utf-8"), newline=""), strict=True)
        if lecteur.fieldnames != COLONNES[table]:
            raise LotInvalide(f"{table} : en-tête différent du contrat Staging")
        lignes = []
        for numero, ligne in enumerate(lecteur, start=2):
            try:
                payload = json.loads(ligne["source_payload"])
                if payload_canonique(payload) != ligne["source_payload"]:
                    raise ValueError("payload non canonique")
                if empreinte_payload(ligne["source_payload"]) != ligne["payload_sha256"]:
                    raise ValueError("payload_sha256 incohérent")
                fichier = ligne["fichier_source"]
                if fichier not in sources or ligne["sha256_source"] != sources[fichier] \
                        or payload.get("sha256_source") != sources[fichier] or payload.get("fichier_source") != fichier:
                    raise ValueError("ligne sans lien avec une source du manifeste")
                ligne["_ligne"] = int(ligne["source_row_number"])
                if table == "mouvement_commune.csv":
                    ligne["_date"] = date.fromisoformat(ligne["date_effet"])
            except (ValueError, KeyError, TypeError) as exc:
                raise LotInvalide(f"{table} ligne {numero} : {exc}") from None
            lignes.append(ligne)
        tables[table] = lignes
    communes = {}
    for ligne in tables["commune_cog.csv"]:
        communes.setdefault(int(ligne["millesime"]), []).append(ligne)
    if set(communes) != {2024, 2025}:
        raise LotInvalide("le lot doit contenir les snapshots 2024 et 2025, rien d'autre")
    for millesime, fichier in ((2024, ARTEFACTS[0]), (2025, ARTEFACTS[1])):
        if len(communes[millesime]) != entrees[fichier]["lignes"] or \
                {x["fichier_source"] for x in communes[millesime]} != {fichier}:
            raise LotInvalide(f"effectif ou source incohérents pour le millésime {millesime}")
    mouvements = tables["mouvement_commune.csv"]
    if len(mouvements) != entrees[ARTEFACTS[3]]["lignes"] or len(tables["departement_cog.csv"]) != entrees[ARTEFACTS[2]]["lignes"]:
        raise LotInvalide("effectif des mouvements ou des départements incohérent avec le manifeste")
    return {"manifeste": manifeste, "communes": communes, "mouvements": mouvements,
            "extracted_at": collecte, "sha_manifeste_source": manifeste["sha256_manifeste_source"],
            "entrees": entrees, "sources": sources}


# ---------------------------------------------------------------------------------------------
# Base de données
# ---------------------------------------------------------------------------------------------

def resoudre_identite(connexion, lot):
    """Transaction d'identité (validée seule) : {artefact: extraction_sk}."""
    resultat = {}
    manifeste = lot["manifeste"]
    collecte = manifeste["collecte"]
    with connexion, connexion.cursor() as cur:
        for code, nom in ((SOURCE_COMMUNES, "COG INSEE — communes d'Occitanie (snapshots au 1er janvier)"),
                          (SOURCE_MOUVEMENTS, "COG INSEE — mouvements de communes (Occitanie)")):
            cur.execute("""INSERT INTO dw.dim_source (source_code, source_name, producer, distributor,
                                                      catalogue_url, licence_reference)
                           VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT (source_code) DO NOTHING""",
                        (code, nom, collecte.get("producteur") or "Insee", "data.gouv.fr",
                         collecte.get("catalogue"), collecte.get("licence")))
        for artefact, source, annee, _ in CIBLES:
            cur.execute("SELECT source_sk FROM dw.dim_source WHERE source_code = %s", (source,))
            source_sk = cur.fetchone()[0]
            metadonnees = {"manifeste_source_sha256": lot["sha_manifeste_source"], "artefact": artefact,
                           "mode_collecte": collecte.get("mode"),
                           "hypothese": "snapshots au 1er janvier ; aucune validité métier déduite (snapshot_only)"}
            cur.execute("""INSERT INTO dw.dim_extraction
                               (source_sk, source_year, scope_hash, file_sha256, source_uri, extracted_at,
                                parser_version, completeness_status, tls_status, metadata)
                           VALUES (%s, %s, %s, %s, %s, %s, %s, 'complete', 'unknown', %s::jsonb)
                           ON CONFLICT (source_sk, source_year, scope_hash, file_sha256) DO NOTHING""",
                        (source_sk, annee, scope_hash(source), lot["sources"][artefact], collecte.get("catalogue"),
                         lot["extracted_at"], PARSER_VERSION, json.dumps(metadonnees, ensure_ascii=False, sort_keys=True)))
            cur.execute("""SELECT extraction_sk, completeness_status FROM dw.dim_extraction
                            WHERE source_sk = %s AND source_year = %s AND scope_hash = %s AND file_sha256 = %s""",
                        (source_sk, annee, scope_hash(source), lot["sources"][artefact]))
            sk, complétude = cur.fetchone()
            if complétude != "complete":
                raise ConflitDeContenu(f"extraction {sk} déjà déclarée « {complétude} » ; le lot la présente complète")
            resultat[artefact] = sk
    return resultat


def _lignes_attendues(lot, artefact):
    if artefact == ARTEFACTS[3]:
        return lot["mouvements"]
    return lot["communes"][2024 if artefact == ARTEFACTS[0] else 2025]


def _tuple_commune(x):
    return (x["code_commune"], x["code_departement"], x["code_region"], x["type_commune"], x["libelle"],
            x["nom_majuscule"], x["payload_sha256"])


def _tuple_mouvement(x):
    return (x["_date"], x["code_mouvement"], x["type_avant"], x["code_avant"], x["libelle_avant"],
            x["type_apres"], x["code_apres"], x["libelle_apres"], x["payload_sha256"])


def _inserer_staging(cur, extraction_sk, annee, artefact, lignes, execute_values):
    if artefact == ARTEFACTS[3]:
        donnees = [(extraction_sk, annee, x["_ligne"], x["_date"], x["code_mouvement"], x["type_avant"], x["code_avant"],
                    x["libelle_avant"], x["type_apres"], x["code_apres"], x["libelle_apres"], x["source_payload"],
                    x["payload_sha256"]) for x in lignes]
        requete = """INSERT INTO stg.cog_commune_movement
                         (extraction_sk, source_year, source_row_number, date_effect, mod, typecom_av, code_insee_av,
                          libelle_av, typecom_ap, code_insee_ap, libelle_ap, source_payload, payload_sha256)
                     VALUES %s ON CONFLICT DO NOTHING"""
        modele = "(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s::jsonb,%s)"
    else:
        donnees = [(extraction_sk, annee, x["_ligne"], x["code_commune"], x["code_departement"], x["code_region"],
                    x["type_commune"], x["libelle"], x["nom_majuscule"], x["source_payload"], x["payload_sha256"])
                   for x in lignes]
        requete = """INSERT INTO stg.cog_commune_snapshot
                         (extraction_sk, source_year, source_row_number, code_insee, code_departement, code_region,
                          type_com, libelle, ncc, source_payload, payload_sha256)
                     VALUES %s ON CONFLICT DO NOTHING"""
        modele = "(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s::jsonb,%s)"
    execute_values(cur, requete, donnees, template=modele)


def _verifier_staging(cur, extraction_sk, artefact, lignes, exception=ConflitDeContenu):
    """ON CONFLICT DO NOTHING ne doit jamais masquer une différence : tout est recomparé."""
    if artefact == ARTEFACTS[3]:
        cur.execute("""SELECT source_row_number, date_effect, mod, typecom_av, code_insee_av, libelle_av, typecom_ap,
                              code_insee_ap, libelle_ap, payload_sha256
                         FROM stg.cog_commune_movement WHERE extraction_sk = %s""", (extraction_sk,))
        attendu = {x["_ligne"]: _tuple_mouvement(x) for x in lignes}
    else:
        cur.execute("""SELECT source_row_number, code_insee, code_departement, code_region, type_com, libelle, ncc,
                              payload_sha256
                         FROM stg.cog_commune_snapshot WHERE extraction_sk = %s""", (extraction_sk,))
        attendu = {x["_ligne"]: _tuple_commune(x) for x in lignes}
    en_base = {r[0]: tuple(r[1:]) for r in cur.fetchall()}
    en_trop = set(en_base) - set(attendu)
    differentes = [k for k, v in attendu.items() if en_base.get(k) != v]
    if en_trop or differentes:
        raise exception(f"{artefact} : {len(differentes)} ligne(s) au contenu différent, {len(en_trop)} ligne(s) "
                        f"en base absente(s) du lot (extraction {extraction_sk})")


def _compter(cur, table, extraction_sk):
    cur.execute(f"SELECT count(*) FROM {table} WHERE extraction_sk = %s", (extraction_sk,))
    return cur.fetchone()[0]


def _appliquer(cur, artefact, extraction_sk):
    fonction = "dw.apply_commune_movements" if artefact == ARTEFACTS[3] else "dw.apply_commune_snapshot"
    cur.execute(f"SELECT {fonction}(%s)", (extraction_sk,))
    return cur.fetchone()[0]


def charger_lot(connexion, lot, extractions):
    """Transaction de lot ; renvoie le dictionnaire de résultat. L'appelant gère rollback et échec."""
    from psycopg2.extras import execute_values
    manifeste_sha = lot["sha_manifeste_source"]
    resultat = {"extractions": []}
    with connexion.cursor() as cur:
        cur.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))", (f"feux:{SOURCE_LOT}:{manifeste_sha}",))
        cur.execute("SELECT infra.begin_lot(%s, %s, %s, %s::jsonb)",
                    (SOURCE_LOT, scope_hash(SOURCE_LOT), manifeste_sha, json.dumps(lot["sources"], sort_keys=True)))
        lot_sk = cur.fetchone()[0]
        resultat["load_lot_sk"] = lot_sk
        cur.execute("SELECT status FROM infra.load_lot WHERE load_lot_sk = %s", (lot_sk,))
        statut = cur.fetchone()[0]
        if statut == "APPLIED":
            for artefact, _, annee, _cible in CIBLES:  # lot déjà appliqué : aucune écriture, contenu recomparé
                _verifier_staging(cur, extractions[artefact], artefact, _lignes_attendues(lot, artefact),
                                  LotAppliqueDifferent)
            resultat["statut"] = "DEJA_APPLIQUE"
            return resultat
        if statut != "VALIDATING":
            raise Reconciliation(f"lot COG dans un état inattendu : {statut}")
        for artefact in ARTEFACTS:  # les cinq sorties, conformes (SHA vérifiés) : celles du DW portent leur cible
            cible = next((c for a, _, _, c in CIBLES if a == artefact), None)
            lignes = len(_lignes_attendues(lot, artefact)) if cible else lot["entrees"][artefact]["lignes"]
            cur.execute("SELECT infra.register_lot_artifact(%s, %s, %s, %s, 'CONFORME', %s, %s)",
                        (lot_sk, artefact, lot["sources"][artefact], lignes, extractions.get(artefact), cible))
        cur.execute("SELECT infra.finish_lot(%s)", (lot_sk,))
        for artefact, source, annee, cible in CIBLES:
            lignes = _lignes_attendues(lot, artefact)
            sk = extractions[artefact]
            cur.execute("SELECT infra.begin_load(%s, %s, %s, %s, %s)",
                        (sk, cible, lot["sources"][artefact], PARSER_VERSION, len(lignes)))
            journal_sk = cur.fetchone()[0]
            _inserer_staging(cur, sk, annee, artefact, lignes, execute_values)
            _verifier_staging(cur, sk, artefact, lignes)
            cible_table = "dw.ref_commune_movement" if artefact == ARTEFACTS[3] else "dw.dim_commune"
            avant = _compter(cur, cible_table, sk)
            appliquees = _appliquer(cur, artefact, sk)
            apres = _compter(cur, cible_table, sk)
            if appliquees != len(lignes) or apres != len(lignes):
                raise Reconciliation(f"{artefact} : {apres} ligne(s) en base pour {len(lignes)} attendue(s)")
            cur.execute("SELECT infra.finish_load(%s, %s, %s, %s, 0)", (journal_sk, len(lignes), apres - avant, avant))
            resultat["extractions"].append({"artefact": artefact, "source_year": annee, "extraction_sk": sk,
                                            "cible": cible, "lignes": len(lignes), "inserees": apres - avant,
                                            "identiques": avant})
        cur.execute("SELECT infra.mark_lot_applied(%s)", (lot_sk,))
        resultat["statut"] = "APPLIQUE"
    return resultat


def consigner_echec(dsn, lot, extractions, erreur):
    """Journalise l'échec de chaque cible dans une transaction séparée."""
    psycopg2 = _psycopg()
    journalises = 0
    for artefact, _, _, cible in CIBLES:
        try:
            with psycopg2.connect(dsn) as connexion, connexion.cursor() as cur:
                cur.execute("SELECT infra.record_load_failure(%s, %s, %s, %s, %s, %s, %s)",
                            (extractions[artefact], cible, lot["sources"][artefact], PARSER_VERSION,
                             len(_lignes_attendues(lot, artefact)), getattr(erreur, "code", "ERREUR_SQL"),
                             str(erreur)[:1000]))
            journalises += 1
        except psycopg2.Error:
            pass
    return journalises == len(CIBLES)


def charger(dossier, dsn):
    """Charge le lot COG ; renvoie {statut, ...}. Aucune exception métier ne sort."""
    psycopg2 = _psycopg()
    lot = lire_lot(dossier)  # LotInvalide : refus avant toute connexion
    connexion = psycopg2.connect(dsn)
    rapport = {"statut": "ECHEC"}
    extractions = None
    try:
        extractions = resoudre_identite(connexion, lot)
        try:
            with connexion:
                rapport = charger_lot(connexion, lot, extractions)
        except (ErreurChargement, psycopg2.Error) as exc:
            connexion.rollback()
            rapport = {"statut": "ECHEC", "code": getattr(exc, "code", None) or "ERREUR_SQL",
                       "erreur": str(exc).strip().splitlines()[0][:300],
                       "journal_echec": consigner_echec(dsn, lot, extractions, exc)}
    except (ErreurChargement, psycopg2.Error) as exc:
        connexion.rollback()
        rapport = {"statut": "ECHEC", "code": getattr(exc, "code", None) or "ERREUR_SQL",
                   "erreur": str(exc).strip().splitlines()[0][:300], "journal_echec": False}
    finally:
        connexion.close()
    return rapport


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("dossier", type=Path, help="dossier Staging COG (tables et cog.manifest.json)")
    a = p.parse_args(argv)
    dsn = os.environ.get("DATABASE_URL")
    if not dsn:
        print("DATABASE_URL doit être défini (jamais en argument ni dans un fichier versionné).", file=sys.stderr)
        return 1
    try:
        resultat = charger(a.dossier, dsn)
    except ErreurChargement as exc:
        print(f"Chargement refusé : {exc}", file=sys.stderr)
        return 1
    print(json.dumps(resultat, ensure_ascii=False, indent=2, default=str))
    return 0 if resultat["statut"] in ("APPLIQUE", "DEJA_APPLIQUE") else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
