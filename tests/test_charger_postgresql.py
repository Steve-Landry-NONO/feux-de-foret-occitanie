"""Chargeur PostgreSQL du Staging météo (#38, #39).

Deux familles de tests :
- vérification du lot, périmètre, couverture, identité : sans base, toujours exécutés ;
- intégration sur un vrai PostgreSQL 16 avec les migrations de Ludovic (PR #44) : exécutés seulement
  si FEUX_TEST_DATABASE_URL (base d'administration jetable) et FEUX_MIGRATIONS_DIR (dossier des
  migrations) sont définis ; sinon ignorés et signalés comme tels, jamais comptés comme réussis.
Données synthétiques ; aucun DDL n'est défini ici.
"""
import csv
import hashlib
import io
import json
import os
import tempfile
import unittest
import uuid
from pathlib import Path
from unittest import mock

from scripts import charger_postgresql as cp
from scripts.consolider_meteo import COLONNES, consolider, empreinte_payload, payload_canonique
from scripts.ingerer_brut import ingerer
from tests.test_consolider_meteo import archive, manifeste_mdf

SOURCE_BRUTE = "meteo_des_forets"
ENTETE = "date,num_dep,niveau_j1,niveau_j2,nom_dep"
OCCITANIE = cp.OCCITANIE
URL = os.environ.get("FEUX_TEST_DATABASE_URL")
MIGRATIONS = os.environ.get("FEUX_MIGRATIONS_DIR")
try:
    import psycopg2
    from psycopg2 import extensions as pg_extensions
except ImportError:  # psycopg2 est optionnel : les tests de base sont alors ignorés
    psycopg2 = None
BASE_DISPONIBLE = bool(URL and MIGRATIONS and psycopg2 and Path(MIGRATIONS).is_dir())


def lignes_archive(jours=("2025-06-03", "2025-06-04"), departements=None, niveau=2):
    departements = OCCITANIE + ["01"] if departements is None else departements
    return [f"{jour}T14:00:00Z,{dep},{niveau},{niveau + 1},Dep {dep}"
            for jour in jours for dep in departements]


class Staging(unittest.TestCase):
    """Fabrique un vrai Staging (consolider_meteo) dans un dossier temporaire."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.racine = Path(tmp.name)
        self.zone, self.depot = self.racine / "brut", self.racine / "depot"
        self.depot.mkdir()

    def produire(self, nom="mdf_2025.csv.gz", lignes=None, annee="2025", sortie="staging", manifeste=True):
        fichier = archive(self.depot, nom, lignes or lignes_archive(), entete=ENTETE)
        sha = hashlib.sha256(fichier.read_bytes()).hexdigest()
        brut = self.zone / ingerer(fichier, SOURCE_BRUTE, self.zone, sha)["chemin_brut"]
        dossier = self.racine / sortie
        r = consolider([brut], dossier, self.zone, manifeste_mdf(self.depot, {brut: annee}) if manifeste else None)
        self.assertEqual(r["statut"], "ECRIT", r)
        return dossier

    def lire(self, dossier):
        with (dossier / "prevision_meteo.csv").open(encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))

    def reecrire(self, dossier, lignes):
        """Réécrit CSV et manifeste de façon cohérente (pour simuler un autre contenu livré)."""
        flux = io.StringIO(newline="")
        ecrivain = csv.DictWriter(flux, fieldnames=COLONNES, lineterminator="\n")
        ecrivain.writeheader()
        ecrivain.writerows(lignes)
        octets = flux.getvalue().encode("utf-8")
        (dossier / "prevision_meteo.csv").write_bytes(octets)
        chemin = dossier / "prevision_meteo.manifest.json"
        manifeste = json.loads(chemin.read_text(encoding="utf-8"))
        manifeste["sha256_sortie"] = hashlib.sha256(octets).hexdigest()
        chemin.write_text(json.dumps(manifeste, ensure_ascii=False), encoding="utf-8")


class TestVerificationDuLot(Staging):
    def test_lot_valide_filtre_les_13_departements_et_garde_le_compte_hors_perimetre(self):
        lot = cp.lire_lot(self.produire())
        (groupe,) = lot["extractions"].values()
        self.assertEqual(len(groupe["lignes"]), 13 * 2 * 2)
        self.assertEqual(groupe["hors_perimetre"], 2 * 2)
        self.assertEqual({x["departement"] for x in groupe["lignes"]}, set(OCCITANIE))
        self.assertEqual(groupe["completude"], "complete")

    def test_une_ligne_source_donne_deux_lignes_de_meme_numero(self):
        (groupe,) = cp.lire_lot(self.produire())["extractions"].values()
        par_ligne = {}
        for x in groupe["lignes"]:
            par_ligne.setdefault(x["source_row_number"], []).append(x["echeance"])
        self.assertTrue(all(sorted(v) == ["J+1", "J+2"] for v in par_ligne.values()))

    def test_csv_modifie_apres_coup_refuse(self):
        dossier = self.produire()
        csv_ = dossier / "prevision_meteo.csv"
        csv_.write_bytes(csv_.read_bytes().replace(b",2,", b",4,", 1))
        with self.assertRaisesRegex(cp.LotInvalide, "empreinte"):
            cp.lire_lot(dossier)

    def test_source_year_absent_refuse(self):
        dossier = self.produire(manifeste=False)
        with self.assertRaisesRegex(cp.LotInvalide, "source_year"):
            cp.lire_lot(dossier)

    def test_payload_falsifie_refuse(self):
        dossier = self.produire()
        lignes = self.lire(dossier)
        lignes[0]["niveau"] = "4" if lignes[0]["niveau"] != "4" else "3"
        lignes[0]["payload_sha256"] = "0" * 64
        self.reecrire(dossier, lignes)
        with self.assertRaisesRegex(cp.LotInvalide, "payload_sha256"):
            cp.lire_lot(dossier)

    def test_validite_incoherente_avec_l_echeance_refusee(self):
        dossier = self.produire()
        lignes = self.lire(dossier)
        lignes[0]["date_validite_calculee"] = "2030-01-01"
        self.reecrire(dossier, lignes)
        with self.assertRaisesRegex(cp.LotInvalide, "validité"):
            cp.lire_lot(dossier)

    def test_archive_hors_manifeste_refusee(self):
        dossier = self.produire()
        lignes = self.lire(dossier)
        lignes[0]["sha256_source"] = "a" * 64
        self.reecrire(dossier, lignes)
        with self.assertRaisesRegex(cp.LotInvalide, "absente des entrées"):
            cp.lire_lot(dossier)

    def test_lot_absent_refuse(self):
        with self.assertRaisesRegex(cp.LotInvalide, "illisible"):
            cp.lire_lot(self.racine / "inexistant")


class TestArchiveHorsPerimetre(Staging):
    def test_archive_sans_ligne_dans_le_perimetre_ignoree_sans_connexion(self):
        lot = cp.lire_lot(self.produire())
        (groupe,) = lot["extractions"].values()
        groupe["lignes"], groupe["periodes"] = [], {}
        with mock.patch.object(cp, "lire_lot", return_value=lot),                 mock.patch.object(cp, "_psycopg") as fausse_base:
            fausse_base.return_value.connect.side_effect = AssertionError("aucune connexion attendue")
            r = cp.charger(self.racine, "postgresql://inutile")
        self.assertEqual(r["extractions"][0]["statut"], "IGNORE")
        self.assertEqual(r["statut"], "OK")


class TestIdentiteEtCouverture(Staging):
    def test_scope_hash_stable_et_sensible_au_perimetre(self):
        self.assertEqual(cp.scope_hash(), cp.scope_hash())
        self.assertRegex(cp.scope_hash(), r"^[0-9a-f]{64}$")
        with mock.patch.object(cp, "OCCITANIE", cp.OCCITANIE[:-1]):
            self.assertNotEqual(cp.scope_hash(), hashlib.sha256(b"").hexdigest())
            autre = cp.scope_hash()
        self.assertNotEqual(autre, cp.scope_hash())

    def test_archive_partielle_si_un_departement_manque(self):
        dossier = self.produire(lignes=lignes_archive(departements=OCCITANIE[:-1]))
        (groupe,) = cp.lire_lot(dossier)["extractions"].values()
        self.assertEqual(groupe["completude"], "partial")

    def test_periodes_de_couverture_sont_les_suites_continues_en_dates_de_validite(self):
        dossier = self.produire(lignes=lignes_archive(jours=("2025-06-03", "2025-06-04", "2025-06-10")))
        (groupe,) = cp.lire_lot(dossier)["extractions"].values()
        from datetime import date
        self.assertEqual(groupe["periodes"]["31"], [(date(2025, 6, 4), date(2025, 6, 7)),
                                                    (date(2025, 6, 11), date(2025, 6, 13))])

    def test_tranche_stable_quand_une_autre_archive_s_ajoute(self):
        premier = self.produire(sortie="a")
        seul = next(iter(cp.lire_lot(premier)["extractions"].values()))["sha256_tranche"]
        fichier = archive(self.depot, "mdf_2026.csv.gz", lignes_archive(jours=("2026-06-03",)), entete=ENTETE)
        sha = hashlib.sha256(fichier.read_bytes()).hexdigest()
        brut2 = self.zone / ingerer(fichier, SOURCE_BRUTE, self.zone, sha)["chemin_brut"]
        brut1 = next((self.zone / SOURCE_BRUTE).glob("*/mdf_2025.csv.gz"))
        r = consolider([brut1, brut2], self.racine / "deux", self.zone,
                       manifeste_mdf(self.depot, {brut1: "2025", brut2: "2026"}))
        self.assertEqual(r["statut"], "ECRIT", r)
        lot = cp.lire_lot(self.racine / "deux")
        tranche = lot["extractions"][hashlib.sha256(brut1.read_bytes()).hexdigest()]["sha256_tranche"]
        self.assertEqual(tranche, seul)
        self.assertEqual(len(lot["extractions"]), 2)


@unittest.skipUnless(BASE_DISPONIBLE, "base PostgreSQL de test non fournie (FEUX_TEST_DATABASE_URL, "
                                       "FEUX_MIGRATIONS_DIR, psycopg2) : tests d'intégration non exécutés")
class TestIntegrationPostgreSQL(Staging):
    @classmethod
    def referentiel(cls, dossier, evidence="verified_source", valid_from="2020-01-01"):
        chemin = Path(dossier) / "departements.json"
        chemin.write_text(json.dumps([
            {"code": c, "libelle": f"Dép. {c} (fixture)", "region": "76", "valid_from": valid_from,
             "valid_to": None, "validity_evidence": evidence,
             "validity_source": "fixture://referentiel-departements-de-test"} for c in OCCITANIE]),
            encoding="utf-8")
        return chemin

    def setUp(self):
        super().setUp()
        self.nom = "feux_t_" + uuid.uuid4().hex[:12]
        admin = psycopg2.connect(URL)
        admin.autocommit = True
        with admin.cursor() as cur:
            cur.execute(f'CREATE DATABASE "{self.nom}"')
        admin.close()
        self.dsn = pg_extensions.make_dsn(URL, dbname=self.nom)
        self.addCleanup(self.supprimer)
        for fichier in sorted(Path(MIGRATIONS).glob("*.sql")):
            with psycopg2.connect(self.dsn) as c, c.cursor() as cur:
                cur.execute(fichier.read_text(encoding="utf-8"))
        self.ref = self.referentiel(self.racine)

    def supprimer(self):
        admin = psycopg2.connect(URL)
        admin.autocommit = True
        with admin.cursor() as cur:
            cur.execute(f'DROP DATABASE IF EXISTS "{self.nom}" WITH (FORCE)')
        admin.close()

    def sql(self, requete, params=None):
        with psycopg2.connect(self.dsn) as c, c.cursor() as cur:
            cur.execute(requete, params)
            return cur.fetchall()

    def charger(self, dossier, **options):
        referentiel = cp.lire_referentiel(options.pop("ref", self.ref))
        return cp.charger(dossier, self.dsn, referentiel, **options)

    def comptes(self):
        return {t: self.sql(f"SELECT count(*) FROM {t}")[0][0]
                for t in ("stg.mdf_prevision", "dw.f_prevision_danger", "dw.dim_extraction",
                          "dw.dim_extraction_reference", "infra.load_journal")}

    # -- chaîne nominale -------------------------------------------------------------------

    def test_une_ligne_source_produit_deux_observations_chargees(self):
        dossier = self.produire(lignes=lignes_archive(jours=("2025-06-03",), departements=["31"]))
        r = self.charger(dossier)
        self.assertEqual(r["statut"], "OK", r)
        self.assertEqual(r["extractions"][0]["statut"], "CHARGE")
        stg = self.sql("SELECT source_row_number, echeance, date_reference, date_validite, niveau_danger, "
                       "source_year, payload_sha256, source_reference_at FROM stg.mdf_prevision "
                       "ORDER BY echeance")
        self.assertEqual([(s[0], s[1], str(s[2]), str(s[3]), s[4], s[5]) for s in stg],
                         [(2, "J+1", "2025-06-03", "2025-06-04", 2, 2025),
                          (2, "J+2", "2025-06-03", "2025-06-05", 3, 2025)])
        self.assertEqual(stg[0][6], stg[1][6])
        self.assertEqual(stg[0][7].isoformat(), "2025-06-03T14:00:00+00:00")
        faits = self.sql("SELECT echeance, niveau_danger, code_departement_source FROM dw.f_prevision_danger "
                         "ORDER BY echeance")
        self.assertEqual(faits, [("J+1", 2, "31"), ("J+2", 3, "31")])

    def test_donnees_nationales_filtrees_sur_les_13_departements(self):
        r = self.charger(self.produire())
        self.assertEqual(r["extractions"][0]["lignes_hors_perimetre"], 4)
        self.assertEqual(self.sql("SELECT count(*) FROM stg.mdf_prevision WHERE code_departement_source = '01'")[0][0], 0)
        self.assertEqual(self.comptes()["dw.f_prevision_danger"], 13 * 2 * 2)

    def test_journal_reconcilie_et_extraction_identifiee_par_ses_quatre_cles(self):
        dossier = self.produire()
        self.charger(dossier)
        (j,) = self.sql("SELECT status, expected_rows, staged_rows, inserted_rows, identical_rows, "
                        "conflict_rows, target_table FROM infra.load_journal")
        self.assertEqual(j, ("RECONCILED", 52, 52, 52, 0, 0, "dw.f_prevision_danger"))
        (x,) = self.sql("SELECT source_year, scope_hash, file_sha256, extracted_at, completeness_status, source_uri "
                        "FROM dw.dim_extraction")
        sha = next(iter(cp.lire_lot(dossier)["extractions"]))
        self.assertEqual((x[0], x[1].strip(), x[2].strip(), x[4]), (2025, cp.scope_hash(), sha, "complete"))
        self.assertEqual(x[3].isoformat(), "2026-11-19T11:03:18+00:00")  # collecte du manifeste, pas la relance
        self.assertEqual(x[5], "https://exemple.invalide/2025")

    def test_dates_alimentees_sur_les_bornes_reelles(self):
        self.charger(self.produire())
        bornes = self.sql("SELECT min(date_key), max(date_key), count(*) FROM dw.dim_date")[0]
        self.assertEqual((str(bornes[0]), str(bornes[1]), bornes[2]), ("2025-06-03", "2025-06-06", 4))

    # -- relance, conflit, échec -----------------------------------------------------------

    def test_relance_identique_ne_reecrit_rien(self):
        dossier = self.produire()
        self.charger(dossier)
        avant = self.comptes()
        journal = self.sql("SELECT load_journal_sk, reconciled_at FROM infra.load_journal")
        r = self.charger(dossier)
        self.assertEqual(r["extractions"][0]["statut"], "DEJA_CHARGE")
        self.assertEqual(self.comptes(), avant)
        self.assertEqual(self.sql("SELECT load_journal_sk, reconciled_at FROM infra.load_journal"), journal)

    def rejeu_apres_alteration(self, table, requete, attendu):
        """Neutralise les triggers (base jetable) pour simuler une dérive du DW après réconciliation."""
        dossier = self.produire()
        self.assertEqual(self.charger(dossier, promouvoir=True)["statut"], "OK")
        with psycopg2.connect(self.dsn) as c, c.cursor() as cur:
            cur.execute(f"ALTER TABLE {table} DISABLE TRIGGER USER")
            cur.execute(requete)
            self.assertEqual(cur.rowcount, 1, requete)
            cur.execute(f"ALTER TABLE {table} ENABLE TRIGGER USER")
        journal = self.sql("SELECT * FROM infra.load_journal")
        (element,) = self.charger(dossier, promouvoir=True)["extractions"]
        self.assertEqual((element["statut"], element.get("code")), ("ECHEC", "CONFLIT_DE_CONTENU"), element)
        self.assertIn(attendu, element["erreur"])
        self.assertFalse(element["journal_echec"])  # un journal RECONCILED n'est jamais réécrit
        self.assertEqual(self.sql("SELECT * FROM infra.load_journal"), journal)

    UN_FAIT = "(SELECT ctid FROM dw.f_prevision_danger ORDER BY departement_sk, date_validite, echeance LIMIT 1)"

    def test_rejeu_detecte_un_niveau_altere_dans_le_dw(self):
        self.rejeu_apres_alteration("dw.f_prevision_danger", "UPDATE dw.f_prevision_danger SET niveau_danger = 4 "
                                    f"WHERE ctid = {self.UN_FAIT}", "dw.f_prevision_danger")

    def test_rejeu_detecte_un_fait_supprime_du_dw(self):
        self.rejeu_apres_alteration("dw.f_prevision_danger", "DELETE FROM dw.f_prevision_danger "
                                    f"WHERE ctid = {self.UN_FAIT}", "dw.f_prevision_danger")

    def test_rejeu_detecte_un_rattachement_departemental_altere(self):
        self.rejeu_apres_alteration("dw.dim_departement", "UPDATE dw.dim_departement SET code_departement = '99' "
                                    "WHERE code_departement = '09'", "dw.f_prevision_danger")

    def test_rejeu_detecte_un_staging_altere(self):
        self.rejeu_apres_alteration("stg.mdf_prevision", "UPDATE stg.mdf_prevision SET niveau_danger = 4 WHERE ctid = "
                                    "(SELECT ctid FROM stg.mdf_prevision ORDER BY source_row_number, echeance LIMIT 1)",
                                    "stg.mdf_prevision")

    def test_rejeu_detecte_une_couverture_disparue(self):
        self.rejeu_apres_alteration("dw.f_source_coverage", "DELETE FROM dw.f_source_coverage WHERE ctid = "
                                    "(SELECT ctid FROM dw.f_source_coverage LIMIT 1)", "dw.f_source_coverage")

    def test_collision_de_cle_avec_contenu_different_bloque_le_lot(self):
        dossier = self.produire()
        self.charger(dossier)
        avant = self.comptes()
        # Même archive (même SHA-256), mais un niveau livré différemment : contenu cohérent en soi.
        lignes = self.lire(dossier)
        cible = next(x for x in lignes if x["departement"] == "31" and x["echeance"] == "J+1")
        payload = json.loads(cible["source_payload"])
        payload["niveau_j1"] = "4"
        for x in lignes:
            if x["source_row_number"] == cible["source_row_number"] and x["departement"] == "31":
                x["source_payload"] = payload_canonique(payload)
                x["payload_sha256"] = empreinte_payload(x["source_payload"])
        cible["niveau"] = "4"
        self.reecrire(dossier, lignes)
        r = self.charger(dossier)
        self.assertEqual(r["statut"], "ECHEC")
        self.assertEqual(r["extractions"][0]["statut"], "ECHEC")
        self.assertIn("Conflit de contenu", r["extractions"][0]["erreur"])
        self.assertEqual(self.comptes(), avant)
        niveau = self.sql("SELECT niveau_danger FROM dw.f_prevision_danger f JOIN dw.dim_departement d "
                          "USING (departement_sk) WHERE d.code_departement = '31' AND echeance = 'J+1' "
                          "ORDER BY date_validite LIMIT 1")[0][0]
        self.assertEqual(niveau, 2)  # jamais mis à jour en silence

    def test_conflit_dans_stg_sans_journal_n_est_pas_masque_par_on_conflict(self):
        dossier = self.produire(lignes=lignes_archive(jours=("2025-06-03",), departements=["31"]))
        lot = cp.lire_lot(dossier)
        sha, groupe = next(iter(lot["extractions"].items()))
        groupe["sha256_source"], groupe["sha256_sortie"] = sha, lot["sha_sortie"]
        connexion = psycopg2.connect(self.dsn)
        sk = cp.resoudre_identite(connexion, groupe, cp.lire_referentiel(self.ref))
        with connexion, connexion.cursor() as cur:  # ligne préexistante au contenu différent
            cur.execute("SELECT dw.ensure_date_range(DATE '2025-06-03', DATE '2025-06-05')")
            cur.execute("""INSERT INTO stg.mdf_prevision (extraction_sk, source_year, source_row_number,
                              code_departement_source, date_reference, date_validite, echeance, niveau_danger,
                              source_reference_at, source_payload, payload_sha256)
                           VALUES (%s, 2025, 2, '31', DATE '2025-06-03', DATE '2025-06-04', 'J+1', 4,
                                   TIMESTAMPTZ '2025-06-03 14:00:00+00', '{"autre":1}'::jsonb, %s)""",
                        (sk, "b" * 64))
        connexion.close()
        r = cp.charger(dossier, self.dsn, cp.lire_referentiel(self.ref))
        self.assertEqual(r["extractions"][0]["statut"], "ECHEC")
        self.assertEqual(self.sql("SELECT count(*) FROM dw.f_prevision_danger")[0][0], 0)

    def test_echec_en_cours_de_chargement_annule_tout_et_est_journalise(self):
        dossier = self.produire()
        with mock.patch.object(cp, "_declarer_couverture", side_effect=cp.Reconciliation("panne simulée")):
            r = self.charger(dossier)
        self.assertEqual(r["statut"], "ECHEC")
        c = self.comptes()
        self.assertEqual((c["stg.mdf_prevision"], c["dw.f_prevision_danger"], c["dw.dim_extraction_reference"]),
                         (0, 0, 0))
        (j,) = self.sql("SELECT status, error_code FROM infra.load_journal")
        self.assertEqual(j, ("FAILED", "RECONCILIATION_REFUSEE"))
        # La reprise après correction de la cause aboutit et réutilise la même extraction.
        r = self.charger(dossier)
        self.assertEqual(r["extractions"][0]["statut"], "CHARGE")
        self.assertEqual(self.sql("SELECT status FROM infra.load_journal"), [("RECONCILED",)])
        self.assertEqual(self.comptes()["dw.dim_extraction"], 1)

    def test_panne_avant_promotion_laisse_la_reference_inchangee(self):
        premier = self.produire(sortie="a")
        self.charger(premier, promouvoir=True)
        reference = self.sql("SELECT extraction_sk FROM dw.dim_extraction_reference")
        self.assertEqual(len(reference), 1)
        # Deuxième livraison de la même année (autre archive), qui échoue avant la fin du lot.
        second = self.produire(nom="mdf_2025_bis.csv.gz", lignes=lignes_archive(niveau=1), sortie="b")
        with mock.patch.object(cp, "_promouvoir", side_effect=cp.Reconciliation("panne avant promotion")):
            r = self.charger(second, promouvoir=True)
        self.assertEqual(r["statut"], "ECHEC")
        self.assertEqual(self.sql("SELECT extraction_sk FROM dw.dim_extraction_reference"), reference)
        self.assertEqual(self.sql("SELECT count(*) FROM dw.f_prevision_danger WHERE extraction_sk <> %s",
                                  (reference[0][0],))[0][0], 0)

    # -- territoire, couverture, promotion -------------------------------------------------

    def test_departement_sans_validite_prouvee_met_le_lot_en_quarantaine(self):
        r = self.charger(self.produire(), ref=self.referentiel(self.racine, evidence="official_reference",
                                                               valid_from="2025-06-05"))
        self.assertEqual(r["extractions"][0]["statut"], "ECHEC")
        self.assertEqual(r["extractions"][0]["code"], "QUARANTAINE_TERRITORIALE")
        self.assertEqual(self.comptes()["dw.f_prevision_danger"], 0)

    def test_sans_referentiel_aucune_validite_n_est_inventee(self):
        r = cp.charger(self.produire(), self.dsn)
        self.assertEqual(r["extractions"][0]["code"], "QUARANTAINE_TERRITORIALE")

    def test_referentiel_sans_preuve_refuse(self):
        chemin = self.racine / "sans_preuve.json"
        chemin.write_text(json.dumps([{"code": "31", "valid_from": "2020-01-01",
                                       "validity_evidence": "unverified", "validity_source": ""}]), encoding="utf-8")
        with self.assertRaises(cp.LotInvalide):
            cp.lire_referentiel(chemin)

    def test_couverture_declaree_par_departement_et_periode(self):
        self.charger(self.produire(lignes=lignes_archive(jours=("2025-06-03", "2025-06-04", "2025-06-10"))))
        lignes = self.sql("SELECT d.code_departement, lower(c.coverage_period)::text, upper(c.coverage_period)::text, "
                          "c.coverage_status FROM dw.f_source_coverage c JOIN dw.dim_departement d USING (departement_sk) "
                          "WHERE d.code_departement = '31' ORDER BY 2")
        self.assertEqual(lignes, [("31", "2025-06-04", "2025-06-07", "complete"),
                                  ("31", "2025-06-11", "2025-06-13", "complete")])

    def test_promotion_seulement_apres_reconciliation_et_si_complete(self):
        dossier = self.produire()
        r = self.charger(dossier)
        self.assertFalse(r["extractions"][0]["promu"])
        self.assertEqual(self.comptes()["dw.dim_extraction_reference"], 0)
        r = self.charger(dossier, promouvoir=True)
        self.assertTrue(r["extractions"][0]["promu"])
        self.assertEqual(self.comptes()["dw.dim_extraction_reference"], 1)

    def test_archive_partielle_chargee_mais_jamais_promue(self):
        dossier = self.produire(lignes=lignes_archive(departements=OCCITANIE[:-1]))
        r = self.charger(dossier, promouvoir=True)
        self.assertEqual(r["extractions"][0]["completude"], "partial")
        self.assertFalse(r["extractions"][0]["promu"])
        self.assertEqual(self.comptes()["dw.dim_extraction_reference"], 0)


    def test_ligne_de_commande(self):
        from scripts.charger_postgresql import main
        dossier = self.produire()
        with mock.patch.dict(os.environ, {"DATABASE_URL": self.dsn}):
            self.assertEqual(main([str(dossier), "--referentiel-departements", str(self.ref)]), 0)
        with mock.patch.dict(os.environ, {"DATABASE_URL": ""}):
            self.assertEqual(main([str(dossier)]), 1)


if __name__ == "__main__":
    unittest.main()
