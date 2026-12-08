"""Charger le Staging COG INSEE dans l'entrepôt PostgreSQL de Ludovic (tickets #38, #39).

Usage :
    DATABASE_URL=postgresql://... python scripts/charger_cog_postgresql.py data/processed/insee_cog

Le chargeur n'écrit AUCUN DDL : il utilise les migrations 011, 013 et 015 à 018 de la PR #44
(stg.cog_commune_snapshot, stg.cog_commune_movement, dw.dim_commune, dw.ref_commune_movement,
infra.cog_artifact_validation, infra.begin_lot, register_lot_artifact, finish_lot, mark_lot_applied,
dw.apply_commune_*).
Il ne lit que les tables et le manifeste produits par consolider_cog.py.

Le LOT COG est l'unité logique. Ses cinq sorties ont chacune une extraction, une cible et un
journal réconcilié (contrat de la migration 015) : communes 2024 et 2025 vers dw.dim_commune,
mouvements vers dw.ref_commune_movement, départements et écarts vers une attestation de contrôle
(infra.cog_artifact_validation), qui n'est pas un chargement dimensionnel. Tout est écrit dans UNE
SEULE transaction ; une erreur sur l'une des cinq cibles annule tout.

Étapes :
  1. Vérification du lot Staging avant toute connexion (empreintes, colonnes, payloads, cinq
     sorties, collecte, 13 départements, écarts recalculés depuis les communes).
  2. Transaction d'identité (validée seule) : DIM_SOURCE, DIM_EXTRACTION des cinq artefacts.
  3. Transaction de lot : verrou, begin_lot, cinq artefacts, finish_lot, puis par cible
     begin_load, écriture, recomparaison du contenu, finish_load, enfin mark_lot_applied.
  4. Échec : rollback complet, puis infra.record_load_failure dans une transaction séparée.
Un lot déjà APPLIED n'est pas réécrit : artefacts, journaux, staging, DW et attestations sont
recomparés au lot et toute dérive bloque. Un second lot (autre manifeste) est refusé : le contrat
SQL ne prévoit pas de remplacement, le dernier lot valide est conservé.

Codes de sortie : 0 lot appliqué ou déjà appliqué ; 1 refus ou échec.
"""
import argparse
import csv
import hashlib
import io
import json
import os
import sys
from collections import Counter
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
SOURCE_DEPARTEMENTS = "COG_INSEE_OCCITANIE_DEPARTEMENTS"
SOURCE_ECARTS = "COG_INSEE_OCCITANIE_ECARTS"
ATTESTATION = "infra.cog_artifact_validation"
NOMS_SOURCES = {
    SOURCE_COMMUNES: "COG INSEE — communes d'Occitanie (snapshots au 1er janvier)",
    SOURCE_DEPARTEMENTS: "COG INSEE — départements d'Occitanie (fichier de contrôle)",
    SOURCE_MOUVEMENTS: "COG INSEE — mouvements de communes (Occitanie)",
    SOURCE_ECARTS: "COG INSEE — écarts de communes entre millésimes (fichier de contrôle)",
}
PARSER_VERSION = "cog-staging-1/charger-2"
VERSION_SCOPE = 1
ARTEFACTS = ("occitanie_communes_2024.csv", "occitanie_communes_2025.csv", "occitanie_departements_2025.csv",
             "mouvements_communes_2024_2025.csv", "ecarts_communes_2024_2025.csv")
# (artefact, source DW, millésime de l'extraction, cible du journal) dans l'ordre d'application ;
# la correspondance est celle de infra.cog_artifact_contract (migration 015).
CIBLES = (("occitanie_communes_2024.csv", SOURCE_COMMUNES, 2024, "dw.dim_commune"),
          ("occitanie_communes_2025.csv", SOURCE_COMMUNES, 2025, "dw.dim_commune"),
          ("mouvements_communes_2024_2025.csv", SOURCE_MOUVEMENTS, 2025, "dw.ref_commune_movement"),
          ("occitanie_departements_2025.csv", SOURCE_DEPARTEMENTS, 2025, ATTESTATION),
          ("ecarts_communes_2024_2025.csv", SOURCE_ECARTS, 2025, ATTESTATION))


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
    controles = {ARTEFACTS[2]: _controler_departements(tables["departement_cog.csv"]),
                 ARTEFACTS[4]: _controler_ecarts(communes, entrees[ARTEFACTS[4]], manifeste)}
    return {"manifeste": manifeste, "communes": communes, "mouvements": mouvements, "controles": controles,
            "extracted_at": collecte, "sha_manifeste_source": manifeste["sha256_manifeste_source"],
            "entrees": entrees, "sources": sources}


def _controler_departements(lignes):
    """Preuve de contrôle des 13 départements (attestation, pas un chargement de dimension)."""
    codes = sorted(x["code_departement"] for x in lignes)
    if codes != sorted(OCCITANIE) or any(x["code_region"] != "76" or x["millesime"] != "2025"
                                         or x["fichier_source"] != ARTEFACTS[2] for x in lignes):
        raise LotInvalide("départements : les 13 départements de la région 76 au millésime 2025 sont attendus")
    empreintes = "\n".join(sorted(x["payload_sha256"] for x in lignes))
    return {"controle": "13 départements attendus, région 76, millésime 2025", "codes": codes,
            "sha256_lignes": hashlib.sha256(empreintes.encode("ascii")).hexdigest()}


def _controler_ecarts(communes, entree, manifeste):
    """Recalcule les écarts depuis les deux snapshots ; le Staging a déjà comparé les lignes exactes."""
    avant, apres = ({x["code_commune"]: (x["code_departement"], x["libelle"]) for x in communes[a]}
                    for a in (2024, 2025))
    statuts = Counter("apparu" if c not in avant else "disparu" if c not in apres else "attribut_modifie"
                      for c in avant.keys() | apres.keys() if avant.get(c) != apres.get(c))
    declares = (manifeste.get("metriques") or {}).get("ecarts")
    if sum(statuts.values()) != entree["lignes"] or dict(statuts) != declares:
        raise LotInvalide(f"écarts : {sum(statuts.values())} recalculés depuis les communes, "
                          f"{entree['lignes']} dans le fichier source")
    return {"controle": "écarts recalculés depuis les communes 2024 et 2025",
            "ecarts_par_statut": dict(sorted(statuts.items())),
            "portee": "égalité exacte des lignes vérifiée au Staging ; effectifs par statut au chargement"}


# ---------------------------------------------------------------------------------------------
# Base de données
# ---------------------------------------------------------------------------------------------

def resoudre_identite(connexion, lot):
    """Transaction d'identité (validée seule) : {artefact: extraction_sk}."""
    resultat = {}
    manifeste = lot["manifeste"]
    collecte = manifeste["collecte"]
    with connexion, connexion.cursor() as cur:
        for code, nom in NOMS_SOURCES.items():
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


def _attendues(lot, artefact, cible):
    """Cardinalité du journal : une attestation vaut une ligne, quel que soit l'effectif du fichier."""
    return 1 if cible == ATTESTATION else len(_lignes_attendues(lot, artefact))


def _effectif_source(lot, artefact):
    return lot["entrees"][artefact]["lignes"]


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


def _attestation_attendue(lot, artefact):
    return (artefact, _effectif_source(lot, artefact), lot["sources"][artefact], lot["sha_manifeste_source"],
            lot["controles"][artefact])


def _lire_attestation(cur, extraction_sk):
    cur.execute("""SELECT artifact_name, source_row_count, rtrim(output_sha256), rtrim(manifest_sha256),
                          validation_evidence
                     FROM infra.cog_artifact_validation WHERE extraction_sk = %s""", (extraction_sk,))
    ligne = cur.fetchone()
    return None if ligne is None else tuple(ligne)


def _attester(cur, artefact, extraction_sk, lot):
    """Persiste la preuve de contrôle d'un fichier qui n'alimente aucune dimension."""
    nom, effectif, empreinte, manifeste_sha, preuve = _attestation_attendue(lot, artefact)
    cur.execute("""INSERT INTO infra.cog_artifact_validation
                       (extraction_sk, artifact_name, source_row_count, output_sha256, manifest_sha256,
                        validation_evidence)
                   VALUES (%s, %s, %s, %s, %s, %s::jsonb) ON CONFLICT (extraction_sk) DO NOTHING""",
                (extraction_sk, nom, effectif, empreinte, manifeste_sha,
                 json.dumps(preuve, ensure_ascii=False, sort_keys=True)))
    if _lire_attestation(cur, extraction_sk) != _attestation_attendue(lot, artefact):
        raise ConflitDeContenu(f"infra.cog_artifact_validation : attestation différente pour {artefact}")


def _verifier_dw(cur, extraction_sk, artefact, annee, lignes):
    """Recompare les lignes réellement présentes dans le DW (et non le seul staging)."""
    if artefact == ARTEFACTS[3]:
        table = "dw.ref_commune_movement"
        cur.execute("""SELECT source_row_number, date_effect, mod, typecom_av, code_insee_av, libelle_av,
                              typecom_ap, code_insee_ap, libelle_ap, payload_sha256, source_payload
                         FROM dw.ref_commune_movement WHERE extraction_sk = %s""", (extraction_sk,))
        attendu = {x["_ligne"]: _tuple_mouvement(x) + (json.loads(x["source_payload"]),) for x in lignes}
        en_base = {r[0]: tuple(r[1:]) for r in cur.fetchall()}
    else:
        table = "dw.dim_commune"
        cur.execute("""SELECT code_insee, code_departement, code_region, type_com, libelle, ncc, payload_sha256,
                              millesime_cog, observed_from, observed_to, is_latest_observed, validity_evidence
                         FROM dw.dim_commune WHERE extraction_sk = %s""", (extraction_sk,))
        # 2024 est fermé par l'observation 2025 ; 2025 reste la dernière observation.
        periode = (date(2024, 1, 1), date(2025, 1, 1), False) if annee == 2024 else (date(2025, 1, 1), None, True)
        attendu = {x["code_commune"]: _tuple_commune(x)[1:] + (annee, *periode, "snapshot_only") for x in lignes}
        en_base = {r[0]: tuple(r[1:]) for r in cur.fetchall()}
    if en_base != attendu:
        ecarts = len({k for k in attendu.keys() | en_base.keys() if attendu.get(k) != en_base.get(k)})
        raise LotAppliqueDifferent(f"{table} : {ecarts} ligne(s) différente(s) du lot (extraction {extraction_sk})")


def _verifier_lot_applique(cur, lot_sk, lot, extractions):
    """Rejeu d'un lot APPLIED : aucune écriture ; toute dérive de la base bloque."""
    cur.execute("""SELECT artifact_name, rtrim(output_sha256), row_count, validation_status, extraction_sk,
                          target_table
                     FROM infra.load_lot_artifact WHERE load_lot_sk = %s""", (lot_sk,))
    artefacts = {r[0]: tuple(r[1:]) for r in cur.fetchall()}
    attendus = {a: (lot["sources"][a], _effectif_source(lot, a), "CONFORME", extractions[a], c)
                for a, _, _, c in CIBLES}
    if artefacts != attendus:
        raise LotAppliqueDifferent(f"infra.load_lot_artifact : lot {lot_sk} différent des cinq artefacts attendus")
    for artefact, _, annee, cible in CIBLES:
        sk = extractions[artefact]
        cur.execute("""SELECT status, rtrim(output_sha256), expected_rows FROM infra.load_journal
                        WHERE extraction_sk = %s AND target_table = %s""", (sk, cible))
        if cur.fetchone() != ("RECONCILED", lot["sources"][artefact], _attendues(lot, artefact, cible)):
            raise LotAppliqueDifferent(f"infra.load_journal : {artefact} sans journal réconcilié conforme")
        if cible == ATTESTATION:
            if _lire_attestation(cur, sk) != _attestation_attendue(lot, artefact):
                raise LotAppliqueDifferent(f"infra.cog_artifact_validation : attestation différente pour {artefact}")
        else:
            lignes = _lignes_attendues(lot, artefact)
            _verifier_staging(cur, sk, artefact, lignes, LotAppliqueDifferent)
            _verifier_dw(cur, sk, artefact, annee, lignes)


def _charger_cible(cur, artefact, annee, cible, extraction_sk, lot, execute_values):
    """Journal, écriture et réconciliation d'une des cinq cibles ; renvoie son résumé."""
    attendues = _attendues(lot, artefact, cible)
    cur.execute("SELECT infra.begin_load(%s, %s, %s, %s, %s)",
                (extraction_sk, cible, lot["sources"][artefact], PARSER_VERSION, attendues))
    journal_sk = cur.fetchone()[0]
    avant = _compter(cur, cible, extraction_sk)
    if cible == ATTESTATION:
        _attester(cur, artefact, extraction_sk, lot)
    else:
        lignes = _lignes_attendues(lot, artefact)
        _inserer_staging(cur, extraction_sk, annee, artefact, lignes, execute_values)
        _verifier_staging(cur, extraction_sk, artefact, lignes)
        appliquees = _appliquer(cur, artefact, extraction_sk)
        if appliquees != attendues:
            raise Reconciliation(f"{artefact} : {appliquees} ligne(s) appliquée(s) pour {attendues} attendue(s)")
    apres = _compter(cur, cible, extraction_sk)
    if apres != attendues:
        raise Reconciliation(f"{artefact} : {apres} ligne(s) en base pour {attendues} attendue(s)")
    cur.execute("SELECT infra.finish_load(%s, %s, %s, %s, 0)", (journal_sk, attendues, apres - avant, avant))
    return {"artefact": artefact, "source_year": annee, "extraction_sk": extraction_sk, "cible": cible,
            "lignes_source": _effectif_source(lot, artefact), "inserees": apres - avant, "identiques": avant}


def charger_lot(connexion, lot, extractions):
    """Transaction de lot ; renvoie le dictionnaire de résultat. L'appelant gère rollback et échec."""
    from psycopg2.extras import execute_values
    manifeste_sha = lot["sha_manifeste_source"]
    resultat = {"extractions": []}
    with connexion.cursor() as cur:
        cur.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))", (f"feux:{SOURCE_LOT}",))
        cur.execute("""SELECT load_lot_sk FROM infra.load_lot
                        WHERE source_code = %s AND status = 'APPLIED' AND rtrim(manifest_sha256) <> %s""",
                    (SOURCE_LOT, manifeste_sha))
        autre = cur.fetchone()
        if autre:
            raise ConflitDeContenu(f"un autre lot COG est déjà appliqué (lot {autre[0]}) : remplacement non prévu "
                                   "par le contrat, le dernier lot valide est conservé")
        cur.execute("SELECT infra.begin_lot(%s, %s, %s, %s::jsonb)",
                    (SOURCE_LOT, scope_hash(SOURCE_LOT), manifeste_sha, json.dumps(lot["sources"], sort_keys=True)))
        lot_sk = cur.fetchone()[0]
        resultat["load_lot_sk"] = lot_sk
        cur.execute("SELECT status FROM infra.load_lot WHERE load_lot_sk = %s", (lot_sk,))
        statut = cur.fetchone()[0]
        if statut == "APPLIED":
            _verifier_lot_applique(cur, lot_sk, lot, extractions)
            resultat["statut"] = "DEJA_APPLIQUE"
            return resultat
        if statut != "VALIDATING":
            raise Reconciliation(f"lot COG dans un état inattendu : {statut}")
        for artefact, _, _, cible in CIBLES:
            cur.execute("SELECT infra.register_lot_artifact(%s, %s, %s, %s, 'CONFORME', %s, %s)",
                        (lot_sk, artefact, lot["sources"][artefact], _effectif_source(lot, artefact),
                         extractions[artefact], cible))
        cur.execute("SELECT infra.finish_lot(%s)", (lot_sk,))
        for artefact, _, annee, cible in CIBLES:
            resultat["extractions"].append(
                _charger_cible(cur, artefact, annee, cible, extractions[artefact], lot, execute_values))
        cur.execute("SELECT infra.mark_lot_applied(%s)", (lot_sk,))
        resultat["statut"] = "APPLIQUE"
    return resultat


def consigner_echec(dsn, lot, extractions, erreur):
    """Journalise l'échec de chaque cible dans une transaction séparée ; True si les cinq journaux
    sont FAILED (un journal RECONCILED n'est jamais réécrit : la réponse est alors False)."""
    psycopg2 = _psycopg()
    journalises = 0
    for artefact, _, _, cible in CIBLES:
        try:
            with psycopg2.connect(dsn) as connexion, connexion.cursor() as cur:
                cur.execute("SELECT infra.record_load_failure(%s, %s, %s, %s, %s, %s, %s)",
                            (extractions[artefact], cible, lot["sources"][artefact], PARSER_VERSION,
                             _attendues(lot, artefact, cible), getattr(erreur, "code", "ERREUR_SQL"),
                             str(erreur)[:1000]))
                cur.execute("SELECT status FROM infra.load_journal WHERE extraction_sk = %s AND target_table = %s",
                            (extractions[artefact], cible))
                journalises += cur.fetchone()[0] == "FAILED"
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
