"""Charger le Staging météo (MDF) dans l'entrepôt PostgreSQL de Ludovic (tickets #38, #39).

Usage :
    DATABASE_URL=postgresql://... python scripts/charger_postgresql.py data/processed/meteo
        [--referentiel-departements FICHIER.json] [--promouvoir]

Le chargeur n'écrit AUCUN DDL : il utilise les tables, contraintes et fonctions des migrations
de database/migrations (PR #44). Il ne lit que le CSV et le manifeste produits par
consolider_meteo.py, jamais la couche brute.

Étapes :
  1. Vérification du lot Staging : empreinte du CSV, colonnes, source_year présent, payload
     canonique et son SHA-256, cohérence de la validité (J+1 / J+2), appartenance de chaque
     archive au manifeste. Toute anomalie refuse le lot entier avant toute connexion.
  2. Filtre explicite sur les 13 départements d'Occitanie (le Staging reste national).
  3. Par archive source (une extraction) :
       a. transaction d'identité : DIM_SOURCE, DIM_EXTRACTION (source, année, scope_hash,
          SHA-256 du fichier brut) et, si fourni, référentiel départemental avec preuve ;
       b. transaction de données : verrou, infra.begin_load, dates réelles, stg.mdf_prevision,
          comparaison du contenu, dw.f_prevision_danger, couverture, infra.finish_load
          (réconciliation) et, si demandé, promotion en référence ;
       c. en cas d'échec : rollback de (b), puis infra.record_load_failure dans une transaction
          séparée.
  Un contenu différent sous une clé existante bloque le lot : jamais ignoré, jamais mis à jour.
  Un département sans version valide prouvée à la date du fait met le lot en quarantaine
  (aucune validité n'est inventée). Une archive déjà réconciliée avec le même contenu n'est
  pas réécrite.

Codes de sortie : 0 toutes les archives chargées ou déjà chargées ; 1 refus ou échec.
"""
import argparse
import csv
import hashlib
import io
import json
import os
import sys
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
if str(RACINE) not in sys.path:  # permet « python scripts/charger_postgresql.py » depuis n'importe où
    sys.path.insert(0, str(RACINE))

from scripts.consolider_meteo import (COLONNES, MANIFESTE, OCCITANIE, TABLE, empreinte_payload,  # noqa: E402
                                      payload_canonique)
from scripts.ingerer_brut import decrire_erreur, lire_json  # noqa: E402

SOURCE_CODE = "MDF_ARCHIVES_OCCITANIE"
CIBLE = "dw.f_prevision_danger"
PARSER_VERSION = "meteo-staging-1/charger-1"
VERSION_SCOPE = 1
EVIDENCES = {"official_movement", "official_reference", "verified_source"}


class ErreurChargement(Exception):
    """Refus ou échec de chargement ; code court pour le journal."""
    code = "ECHEC_CHARGEMENT"


class LotInvalide(ErreurChargement):
    code = "LOT_STAGING_INVALIDE"


class Quarantaine(ErreurChargement):
    code = "QUARANTAINE_TERRITORIALE"


class ConflitDeContenu(ErreurChargement):
    code = "CONFLIT_DE_CONTENU"


class Reconciliation(ErreurChargement):
    code = "RECONCILIATION_REFUSEE"


# ---------------------------------------------------------------------------------------------
# Identité de l'extraction
# ---------------------------------------------------------------------------------------------

def scope_hash():
    """SHA-256 du périmètre canonique versionné (source, départements triés, filtres, couverture).

    L'année n'en fait pas partie : elle est portée séparément par l'identité d'extraction.
    """
    perimetre = {
        "version": VERSION_SCOPE,
        "source_code": SOURCE_CODE,
        "departements": sorted(OCCITANIE),
        "filtre_geographique": "code_departement_source dans la liste des départements",
        "filtre_metier": "aucun",
        "couverture": "périodes continues de dates de référence observées dans l'archive, "
                      "pour chacun des départements du périmètre",
    }
    return hashlib.sha256(payload_canonique(perimetre).encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------------------------
# Lecture et vérification du lot Staging (aucun accès base)
# ---------------------------------------------------------------------------------------------

def _horodatage(texte):
    return datetime.strptime(texte, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def lire_lot(dossier):
    """Lot Staging vérifié : {manifeste, sha_sortie, extractions: {sha256_source: {...}}}.

    Lève LotInvalide au premier défaut ; rien n'est filtré ni corrigé.
    """
    dossier = Path(dossier)
    try:
        octets = (dossier / TABLE).read_bytes()
        manifeste = lire_json((dossier / MANIFESTE).read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError) as exc:
        raise LotInvalide(f"lot Staging illisible : {decrire_erreur(exc)}") from None
    sha_sortie = hashlib.sha256(octets).hexdigest()
    if not isinstance(manifeste, dict) or manifeste.get("sha256_sortie") != sha_sortie:
        raise LotInvalide("le CSV ne correspond pas à l'empreinte du manifeste (lot incohérent)")
    if manifeste.get("colonnes") != COLONNES:
        raise LotInvalide("colonnes du manifeste différentes du contrat Staging")
    entrees = {e.get("sha256"): e for e in manifeste.get("entrees", []) if isinstance(e, dict)}
    lecteur = csv.DictReader(io.StringIO(octets.decode("utf-8"), newline=""), strict=True)
    if lecteur.fieldnames != COLONNES:
        raise LotInvalide("en-tête du CSV différent du contrat Staging")
    extractions = {}
    vus = set()
    for numero, ligne in enumerate(lecteur, start=2):
        cle = (ligne["sha256_source"], ligne["departement"], ligne["date_validite_calculee"],
               ligne["echeance"])
        if cle in vus:
            raise LotInvalide(f"clé dupliquée dans le CSV (ligne {numero})")
        vus.add(cle)
        sha = ligne["sha256_source"]
        entree = entrees.get(sha)
        if entree is None:
            raise LotInvalide(f"ligne {numero} : archive {sha[:12]} absente des entrées du manifeste")
        if not ligne["source_year"].isdigit() or len(ligne["source_year"]) != 4:
            raise LotInvalide(f"ligne {numero} : source_year absent ou invalide ; relancer le Staging "
                              "avec le manifeste de collecte (--manifeste)")
        if str(entree.get("source_year")) != ligne["source_year"]:
            raise LotInvalide(f"ligne {numero} : source_year différent de celui du manifeste")
        if not entree.get("date_collecte_utc"):
            raise LotInvalide(f"archive {sha[:12]} : date de collecte absente (extracted_at requis)")
        try:
            payload = json.loads(ligne["source_payload"])
            if payload_canonique(payload) != ligne["source_payload"]:
                raise ValueError("payload non canonique")
            if empreinte_payload(ligne["source_payload"]) != ligne["payload_sha256"]:
                raise ValueError("payload_sha256 incohérent")
            if payload.get("sha256_source") != sha or payload.get("fichier_source") != ligne["fichier_source"]:
                raise ValueError("payload sans lien avec l'archive")
            reference = date.fromisoformat(ligne["date_reference"])
            validite = date.fromisoformat(ligne["date_validite_calculee"])
            decalage = {"J+1": 1, "J+2": 2}[ligne["echeance"]]
            if validite != reference + timedelta(days=decalage):
                raise ValueError("date de validité incohérente avec l'échéance")
            if ligne["niveau"] not in ("1", "2", "3", "4"):
                raise ValueError("niveau hors 1 à 4")
            horodatage = _horodatage(ligne["horodatage_reference_utc"])
            int(ligne["source_row_number"])
        except (ValueError, KeyError, TypeError) as exc:
            raise LotInvalide(f"ligne {numero} : {exc}") from None
        groupe = extractions.setdefault(sha, {"entree": entree, "lignes": [], "hors_perimetre": 0,
                                              "texte": []})
        if ligne["departement"] not in OCCITANIE:
            groupe["hors_perimetre"] += 1
            continue
        groupe["lignes"].append({**ligne, "_reference": reference, "_validite": validite,
                                 "_horodatage": horodatage})
        groupe["texte"].append(ligne)
    for sha, groupe in extractions.items():
        groupe["sha256_tranche"] = _empreinte_tranche(groupe.pop("texte"))
        groupe["completude"], groupe["periodes"] = couverture(groupe["lignes"])
    return {"manifeste": manifeste, "sha_sortie": sha_sortie, "extractions": extractions}


def _empreinte_tranche(lignes):
    """SHA-256 des lignes de l'archive dans le périmètre, resérialisées comme le Staging (CSV, LF).

    C'est l'« output_sha256 » du journal : propre à l'archive, donc stable quand d'autres archives
    s'ajoutent au CSV consolidé. Le SHA-256 du CSV entier reste dans les métadonnées de l'extraction.
    """
    flux = io.StringIO(newline="")
    ecrivain = csv.DictWriter(flux, fieldnames=COLONNES, lineterminator="\n")
    ecrivain.writeheader()
    ecrivain.writerows(lignes)
    return hashlib.sha256(flux.getvalue().encode("utf-8")).hexdigest()


def couverture(lignes):
    """(« complete » ou « partial », {département: [(début, fin exclue)]}) d'une archive.

    Les périodes sont les suites continues de dates de référence observées, exprimées en
    dates de validité [première référence + 1, dernière référence + 2 + 1[. Complète seulement
    si les 13 départements du périmètre sont présents avec exactement les mêmes dates de
    référence ; une archive sans ligne dans le périmètre est partielle.
    """
    par_departement = defaultdict(set)
    for x in lignes:
        par_departement[x["departement"]].add(x["_reference"])
    complete = (set(par_departement) == set(OCCITANIE)
                and len({frozenset(d) for d in par_departement.values()}) == 1)
    periodes = {}
    for code, jours in par_departement.items():
        suites = []
        for jour in sorted(jours):
            if suites and (jour - suites[-1][1]).days == 1:
                suites[-1][1] = jour
            else:
                suites.append([jour, jour])
        periodes[code] = [(a + timedelta(days=1), b + timedelta(days=3)) for a, b in suites]
    return ("complete" if complete else "partial"), periodes


def lire_referentiel(chemin):
    """Référentiel départemental fourni avec sa preuve : liste d'objets (jamais déduit du COG)."""
    try:
        valeurs = lire_json(Path(chemin).read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError) as exc:
        raise LotInvalide(f"référentiel départemental illisible : {decrire_erreur(exc)}") from None
    if not isinstance(valeurs, list):
        raise LotInvalide("référentiel départemental : liste attendue")
    resultat = []
    for v in valeurs:
        try:
            if v["validity_evidence"] not in EVIDENCES or not str(v["validity_source"]).strip():
                raise ValueError("preuve de validité absente ou invalide")
            resultat.append({"code": v["code"], "libelle": v.get("libelle"), "region": v.get("region"),
                             "valid_from": date.fromisoformat(v["valid_from"]),
                             "valid_to": date.fromisoformat(v["valid_to"]) if v.get("valid_to") else None,
                             "evidence": v["validity_evidence"], "source": v["validity_source"]})
        except (KeyError, ValueError, TypeError) as exc:
            raise LotInvalide(f"référentiel départemental invalide : {exc}") from None
    return resultat


# ---------------------------------------------------------------------------------------------
# Base de données
# ---------------------------------------------------------------------------------------------

def _psycopg():
    try:
        import psycopg2
        import psycopg2.extras
    except ImportError:
        raise ErreurChargement("psycopg2 est requis pour charger PostgreSQL (pip install psycopg2-binary)") from None
    return psycopg2


def resoudre_identite(connexion, groupe, referentiel):
    """Transaction d'identité (validée seule) : renvoie extraction_sk."""
    entree = groupe["entree"]
    annee = int(entree["source_year"])
    with connexion, connexion.cursor() as cur:
        cur.execute("""INSERT INTO dw.dim_source (source_code, source_name, producer, distributor,
                                                  catalogue_url, licence_reference)
                       VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT (source_code) DO NOTHING""",
                    (SOURCE_CODE, "Météo des forêts — archives annuelles (Occitanie)", "Météo-France",
                     "data.gouv.fr", "https://www.data.gouv.fr/datasets/archives-de-la-meteo-des-forets",
                     entree.get("licence")))
        cur.execute("SELECT source_sk FROM dw.dim_source WHERE source_code = %s", (SOURCE_CODE,))
        source_sk = cur.fetchone()[0]
        for v in referentiel or ():
            cur.execute("""INSERT INTO dw.dim_departement
                               (code_departement, libelle, code_region, valid_from, valid_to, is_current,
                                validity_evidence, validity_source)
                           VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                           ON CONFLICT (code_departement, valid_from) DO NOTHING""",
                        (v["code"], v["libelle"], v["region"], v["valid_from"], v["valid_to"],
                         v["valid_to"] is None, v["evidence"], v["source"]))
        metadonnees = {"sha256_sortie_staging": groupe.get("sha256_sortie"),
                       "identifiant_ressource": entree.get("identifiant_ressource"),
                       "hypothese": "MDF-10 : date de référence non confirmée ; horodatage archive, "
                                    "pas heure de production confirmée",
                       "perimetre": "13 départements d'Occitanie (filtre explicite)"}
        cur.execute("""INSERT INTO dw.dim_extraction
                           (source_sk, source_year, scope_hash, file_sha256, source_uri, extracted_at,
                            parser_version, completeness_status, tls_status, metadata)
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'unknown', %s::jsonb)
                       ON CONFLICT (source_sk, source_year, scope_hash, file_sha256) DO NOTHING""",
                    (source_sk, annee, scope_hash(), groupe["sha256_source"], entree.get("source_uri"),
                     entree["date_collecte_utc"], PARSER_VERSION, groupe["completude"],
                     json.dumps(metadonnees, ensure_ascii=False, sort_keys=True)))
        cur.execute("""SELECT extraction_sk, completeness_status FROM dw.dim_extraction
                        WHERE source_sk = %s AND source_year = %s AND scope_hash = %s AND file_sha256 = %s""",
                    (source_sk, annee, scope_hash(), groupe["sha256_source"]))
        extraction_sk, complétude = cur.fetchone()
    if complétude != groupe["completude"]:
        raise ConflitDeContenu(f"extraction {extraction_sk} déjà déclarée « {complétude} » ; "
                               f"le lot la présente « {groupe['completude']} »")
    return extraction_sk


def charger_donnees(connexion, extraction_sk, groupe, promouvoir):
    """Transaction de données ; renvoie le dictionnaire de résultat. L'appelant gère rollback/échec."""
    psycopg2 = _psycopg()
    from psycopg2.extras import execute_values
    lignes = groupe["lignes"]
    annee = int(groupe["entree"]["source_year"])
    attendues = len(lignes)
    resultat = {"lignes_perimetre": attendues, "lignes_hors_perimetre": groupe["hors_perimetre"]}
    with connexion.cursor() as cur:
        cur.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
                    (f"feux:{SOURCE_CODE}:{extraction_sk}",))
        cur.execute("SELECT status, rtrim(output_sha256), expected_rows FROM infra.load_journal "
                    "WHERE extraction_sk = %s AND target_table = %s", (extraction_sk, CIBLE))
        journal = cur.fetchone()
        if journal and journal[0] == "RECONCILED" and journal[1] == groupe["sha256_tranche"]:
            if journal[2] != attendues:
                raise ConflitDeContenu(f"infra.load_journal : {journal[2]} ligne(s) réconciliée(s) pour "
                                       f"{attendues} attendue(s) (extraction {extraction_sk})")
            _verifier_charge(cur, extraction_sk, annee, groupe)  # rejeu : aucune écriture, tout est relu
            resultat.update(statut="DEJA_CHARGE", inserees=0, identiques=attendues)
        else:
            cur.execute("SELECT infra.begin_load(%s, %s, %s, %s, %s)",
                        (extraction_sk, CIBLE, groupe["sha256_tranche"], PARSER_VERSION, attendues))
            journal_sk = cur.fetchone()[0]
            if attendues:
                cur.execute("SELECT dw.ensure_date_range(%s, %s)",
                            (min(x["_reference"] for x in lignes), max(x["_validite"] for x in lignes)))
            _inserer_staging(cur, extraction_sk, annee, lignes, execute_values)
            _verifier_staging(cur, extraction_sk, lignes)
            _inserer_faits(cur, extraction_sk, annee, attendues, resultat)
            _declarer_couverture(cur, extraction_sk, groupe, annee)
            cur.execute("SELECT infra.finish_load(%s, %s, %s, %s, 0)",
                        (journal_sk, attendues, resultat["inserees"], resultat["identiques"]))
            resultat["statut"] = "CHARGE" if resultat["inserees"] else "DEJA_CHARGE"
        resultat["promu"] = False
        if promouvoir and groupe["completude"] == "complete":
            resultat["promu"] = _promouvoir(cur, extraction_sk, annee)
    return resultat


def _inserer_staging(cur, extraction_sk, annee, lignes, execute_values):
    donnees = [(extraction_sk, annee, int(x["source_row_number"]), x["departement"], x["_reference"],
                x["_validite"], x["echeance"], int(x["niveau"]), x["_horodatage"],
                x["source_payload"], x["payload_sha256"]) for x in lignes]
    if donnees:
        execute_values(cur, """INSERT INTO stg.mdf_prevision
                                   (extraction_sk, source_year, source_row_number, code_departement_source,
                                    date_reference, date_validite, echeance, niveau_danger,
                                    source_reference_at, source_payload, payload_sha256)
                               VALUES %s ON CONFLICT DO NOTHING""",
                       donnees, template="(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s::jsonb,%s)")


def _verifier_staging(cur, extraction_sk, lignes):
    """ON CONFLICT DO NOTHING ne doit jamais masquer une différence : tout est recomparé."""
    cur.execute("""SELECT source_row_number, echeance, code_departement_source, date_reference, date_validite,
                          niveau_danger, source_reference_at, payload_sha256
                     FROM stg.mdf_prevision WHERE extraction_sk = %s""", (extraction_sk,))
    en_base = {(r[0], r[1]): r[2:] for r in cur.fetchall()}
    attendu = {(int(x["source_row_number"]), x["echeance"]):
               (x["departement"], x["_reference"], x["_validite"], int(x["niveau"]), x["_horodatage"],
                x["payload_sha256"]) for x in lignes}
    en_trop = set(en_base) - set(attendu)
    differentes = [k for k, v in attendu.items() if en_base.get(k) != v]
    if en_trop or differentes:
        raise ConflitDeContenu(
            f"stg.mdf_prevision : {len(differentes)} ligne(s) au contenu différent, "
            f"{len(en_trop)} ligne(s) en base absente(s) du lot (extraction {extraction_sk})")


def _verifier_charge(cur, extraction_sk, annee, groupe):
    """Rejeu d'une extraction réconciliée : staging, faits, rattachement et couverture relus en base."""
    lignes = groupe["lignes"]
    _verifier_staging(cur, extraction_sk, lignes)
    cur.execute("""SELECT f.code_departement_source, f.date_validite, f.echeance, f.date_reference,
                          f.niveau_danger, f.source_reference_at, f.payload_sha256, f.source_year,
                          f.source_payload, d.code_departement,
                          f.date_validite >= d.valid_from AND (d.valid_to IS NULL OR f.date_validite < d.valid_to)
                     FROM dw.f_prevision_danger f LEFT JOIN dw.dim_departement d USING (departement_sk)
                    WHERE f.extraction_sk = %s""", (extraction_sk,))
    en_base = {(r[0], r[1], r[2]): tuple(r[3:]) for r in cur.fetchall()}
    attendu = {(x["departement"], x["_validite"], x["echeance"]):
               (x["_reference"], int(x["niveau"]), x["_horodatage"], x["payload_sha256"], annee,
                json.loads(x["source_payload"]), x["departement"], True) for x in lignes}
    if en_base != attendu:
        ecarts = len({k for k in attendu.keys() | en_base.keys() if attendu.get(k) != en_base.get(k)})
        raise ConflitDeContenu(f"dw.f_prevision_danger : {ecarts} fait(s) différent(s) du lot "
                               f"(extraction {extraction_sk})")
    cur.execute("""SELECT d.code_departement, lower(c.coverage_period), upper(c.coverage_period), c.coverage_status
                     FROM dw.f_source_coverage c JOIN dw.dim_departement d USING (departement_sk)
                    WHERE c.extraction_sk = %s""", (extraction_sk,))
    couverture_base = sorted(tuple(r) for r in cur.fetchall())
    couverture_lot = sorted((code, debut, fin, groupe["completude"])
                            for code, periodes in groupe["periodes"].items() for debut, fin in periodes)
    if couverture_base != couverture_lot:
        raise ConflitDeContenu(f"dw.f_source_coverage : couverture différente du lot (extraction {extraction_sk})")


def _inserer_faits(cur, extraction_sk, annee, attendues, resultat):
    cur.execute("""SELECT s.code_departement_source, min(s.date_validite), count(*)
                     FROM stg.mdf_prevision s
                    WHERE s.extraction_sk = %s
                      AND NOT EXISTS (SELECT 1 FROM dw.dim_departement d
                                       WHERE d.code_departement = s.code_departement_source
                                         AND s.date_validite >= d.valid_from
                                         AND (d.valid_to IS NULL OR s.date_validite < d.valid_to)
                                         AND d.validity_evidence <> 'unverified'
                                         AND d.validity_source IS NOT NULL)
                    GROUP BY 1 ORDER BY 1""", (extraction_sk,))
    non_resolus = cur.fetchall()
    if non_resolus:
        detail = ", ".join(f"{c} dès {d} ({n} ligne(s))" for c, d, n in non_resolus[:13])
        raise Quarantaine("validité départementale non prouvée à la date des faits, lot en quarantaine : "
                          + detail)
    cur.execute("SELECT count(*) FROM dw.f_prevision_danger WHERE extraction_sk = %s", (extraction_sk,))
    avant = cur.fetchone()[0]
    cur.execute("""INSERT INTO dw.f_prevision_danger
                       (extraction_sk, source_year, departement_sk, code_departement_source, date_validite,
                        date_reference, echeance, niveau_danger, source_reference_at, source_payload,
                        payload_sha256)
                   SELECT s.extraction_sk, s.source_year, d.departement_sk, s.code_departement_source,
                          s.date_validite, s.date_reference, s.echeance, s.niveau_danger,
                          s.source_reference_at, s.source_payload, s.payload_sha256
                     FROM stg.mdf_prevision s
                     JOIN dw.dim_departement d
                       ON d.code_departement = s.code_departement_source
                      AND s.date_validite >= d.valid_from
                      AND (d.valid_to IS NULL OR s.date_validite < d.valid_to)
                      AND d.validity_evidence <> 'unverified' AND d.validity_source IS NOT NULL
                    WHERE s.extraction_sk = %s
                   ON CONFLICT DO NOTHING""", (extraction_sk,))
    cur.execute("SELECT count(*) FROM dw.f_prevision_danger WHERE extraction_sk = %s", (extraction_sk,))
    apres = cur.fetchone()[0]
    cur.execute("""SELECT count(*) FROM stg.mdf_prevision s
                     JOIN dw.f_prevision_danger f
                       ON f.extraction_sk = s.extraction_sk AND f.code_departement_source = s.code_departement_source
                      AND f.date_validite = s.date_validite AND f.echeance = s.echeance
                    WHERE s.extraction_sk = %s
                      AND (f.niveau_danger <> s.niveau_danger OR f.payload_sha256 <> s.payload_sha256
                           OR f.date_reference <> s.date_reference
                           OR f.source_reference_at IS DISTINCT FROM s.source_reference_at)""", (extraction_sk,))
    divergentes = cur.fetchone()[0]
    if divergentes:
        raise ConflitDeContenu(f"dw.f_prevision_danger : {divergentes} fait(s) au contenu différent du staging")
    resultat["inserees"] = apres - avant
    resultat["identiques"] = avant
    if apres != attendues:
        raise Reconciliation(f"faits en base {apres} différents des lignes attendues {attendues}")


def _declarer_couverture(cur, extraction_sk, groupe, annee):
    cur.execute("SELECT source_sk FROM dw.dim_extraction WHERE extraction_sk = %s", (extraction_sk,))
    source_sk = cur.fetchone()[0]
    for code, periodes in sorted(groupe["periodes"].items()):
        for debut, fin in periodes:
            cur.execute("""SELECT departement_sk FROM dw.dim_departement
                            WHERE code_departement = %s AND validity_evidence <> 'unverified'
                              AND valid_from <= %s AND (valid_to IS NULL OR %s < valid_to)""",
                        (code, debut, debut))
            ligne = cur.fetchone()
            if ligne is None:
                raise Quarantaine(f"aucune version départementale prouvée pour le code {code} au {debut}")
            preuve = {"base": "dates de référence observées dans l'archive",
                      "note": "J+2 absent le premier jour de la période, J+1 absent le dernier ; "
                              "hors période : non couvert (absence, jamais zéro)",
                      "archive": groupe["entree"].get("fichier")}
            cur.execute("""INSERT INTO dw.f_source_coverage
                               (extraction_sk, source_sk, source_year, departement_sk, coverage_period,
                                coverage_status, evidence)
                           VALUES (%s, %s, %s, %s, daterange(%s, %s, '[)'), %s, %s::jsonb)
                           ON CONFLICT DO NOTHING""",
                        (extraction_sk, source_sk, annee, ligne[0], debut, fin, groupe["completude"],
                         json.dumps(preuve, ensure_ascii=False, sort_keys=True)))


def _promouvoir(cur, extraction_sk, annee):
    """Référence de (source, année, scope) après réconciliation, dans la même transaction."""
    cur.execute("SELECT source_sk FROM dw.dim_extraction WHERE extraction_sk = %s", (extraction_sk,))
    source_sk = cur.fetchone()[0]
    cur.execute("""SELECT extraction_sk FROM dw.dim_extraction_reference
                    WHERE source_sk = %s AND source_year = %s AND scope_hash = %s""",
                (source_sk, annee, scope_hash()))
    actuelle = cur.fetchone()
    if actuelle and actuelle[0] == extraction_sk:
        return True
    if actuelle:
        cur.execute("""DELETE FROM dw.dim_extraction_reference
                        WHERE source_sk = %s AND source_year = %s AND scope_hash = %s""",
                    (source_sk, annee, scope_hash()))
    cur.execute("""INSERT INTO dw.dim_extraction_reference (source_sk, source_year, scope_hash, extraction_sk)
                   VALUES (%s, %s, %s, %s)""", (source_sk, annee, scope_hash(), extraction_sk))
    return True


def consigner_echec(dsn, extraction_sk, groupe, erreur):
    """Journalise l'échec dans une transaction séparée ; True si le journal est FAILED (un journal
    RECONCILED n'est jamais réécrit : la réponse est alors False)."""
    psycopg2 = _psycopg()
    try:
        with psycopg2.connect(dsn) as connexion, connexion.cursor() as cur:
            cur.execute("SELECT infra.record_load_failure(%s, %s, %s, %s, %s, %s, %s)",
                        (extraction_sk, CIBLE, groupe["sha256_tranche"], PARSER_VERSION,
                         len(groupe["lignes"]), getattr(erreur, "code", "ERREUR_SQL"), str(erreur)[:1000]))
            cur.execute("SELECT status FROM infra.load_journal WHERE extraction_sk = %s AND target_table = %s",
                        (extraction_sk, CIBLE))
            return cur.fetchone()[0] == "FAILED"
    except psycopg2.Error:
        return False


def charger(dossier, dsn, referentiel=None, promouvoir=False):
    """Charge toutes les archives du lot ; renvoie {statut, extractions: [...]}. Aucune exception
    métier ne sort : elle devient le statut ECHEC de l'archive."""
    psycopg2 = _psycopg()
    lot = lire_lot(dossier)  # LotInvalide : refus avant toute connexion
    rapport = []
    for sha, groupe in sorted(lot["extractions"].items(), key=lambda kv: kv[1]["entree"]["source_year"]):
        groupe["sha256_source"] = sha
        groupe["sha256_sortie"] = lot["sha_sortie"]
        element = {"source_year": int(groupe["entree"]["source_year"]), "archive": groupe["entree"].get("fichier"),
                   "sha256_source": sha, "lignes_perimetre": len(groupe["lignes"]),
                   "lignes_hors_perimetre": groupe["hors_perimetre"], "completude": groupe["completude"]}
        if not groupe["lignes"]:
            element.update(statut="IGNORE", motif="aucune ligne dans le périmètre des 13 départements")
            rapport.append(element)
            continue
        extraction_sk = None
        connexion = psycopg2.connect(dsn)
        try:
            extraction_sk = resoudre_identite(connexion, groupe, referentiel)
            element["extraction_sk"] = extraction_sk
            try:
                with connexion:
                    element.update(charger_donnees(connexion, extraction_sk, groupe, promouvoir))
            except (ErreurChargement, psycopg2.Error) as exc:
                connexion.rollback()
                element.update(statut="ECHEC", code=getattr(exc, "code", None) or "ERREUR_SQL",
                               erreur=str(exc).strip().splitlines()[0][:300])
                element["journal_echec"] = consigner_echec(dsn, extraction_sk, groupe, exc)
        except (ErreurChargement, psycopg2.Error) as exc:
            connexion.rollback()
            element.update(statut="ECHEC", code=getattr(exc, "code", None) or "ERREUR_SQL",
                           erreur=str(exc).strip().splitlines()[0][:300], journal_echec=False)
        finally:
            connexion.close()
        rapport.append(element)
    statut = "ECHEC" if any(e["statut"] == "ECHEC" for e in rapport) else "OK"
    return {"statut": statut, "extractions": rapport}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("dossier", type=Path, help="dossier Staging (prevision_meteo.csv et son manifeste)")
    p.add_argument("--referentiel-departements", type=Path,
                   help="JSON des versions départementales avec preuve (validity_evidence, validity_source)")
    p.add_argument("--promouvoir", action="store_true",
                   help="sélectionner l'extraction complète et réconciliée comme référence")
    a = p.parse_args(argv)
    dsn = os.environ.get("DATABASE_URL")
    if not dsn:
        print("DATABASE_URL doit être défini (jamais en argument ni dans un fichier versionné).", file=sys.stderr)
        return 1
    try:
        referentiel = lire_referentiel(a.referentiel_departements) if a.referentiel_departements else None
        resultat = charger(a.dossier, dsn, referentiel, a.promouvoir)
    except ErreurChargement as exc:
        print(f"Chargement refusé : {exc}", file=sys.stderr)
        return 1
    print(json.dumps(resultat, ensure_ascii=False, indent=2, default=str))
    return 1 if resultat["statut"] == "ECHEC" else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
