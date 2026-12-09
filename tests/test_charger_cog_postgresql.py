"""Chargeur PostgreSQL du Staging COG (#38, #39).

- vérification du lot : sans base, toujours exécutée ;
- intégration sur un vrai PostgreSQL 16 avec les migrations de Ludovic (PR #44) : exécutée seulement
  si FEUX_TEST_DATABASE_URL et FEUX_MIGRATIONS_DIR sont définis ; sinon ignorée et signalée comme telle.
Données synthétiques ; aucun DDL n'est défini ici.
"""
import csv
import hashlib
import io
import json
import os
import unittest
import uuid
from pathlib import Path
from unittest import mock

from scripts import charger_cog_postgresql as cc
from scripts.consolider_cog import COLONNES
from scripts.consolider_meteo import empreinte_payload, payload_canonique
from tests.test_consolider_cog import Base as BaseCog

URL = os.environ.get("FEUX_TEST_DATABASE_URL")
MIGRATIONS = os.environ.get("FEUX_MIGRATIONS_DIR")
try:
    import psycopg2
    from psycopg2 import extensions as pg_extensions
except ImportError:
    psycopg2 = None
BASE_DISPONIBLE = bool(URL and MIGRATIONS and psycopg2 and Path(MIGRATIONS).is_dir())


class Staging(BaseCog):
    """Fabrique un vrai Staging COG (consolider_cog) dans un dossier temporaire."""

    def produire(self):
        r = self.consolider()
        self.assertEqual(r["statut"], "ECRIT", r)
        return self.sortie

    def lire(self, nom):
        with (self.sortie / nom).open(encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))

    def reecrire(self, table, lignes):
        """Réécrit une table et son manifeste de façon cohérente (autre contenu livré)."""
        flux = io.StringIO(newline="")
        ecrivain = csv.DictWriter(flux, fieldnames=COLONNES[table], lineterminator="\n")
        ecrivain.writeheader()
        ecrivain.writerows(lignes)
        octets = flux.getvalue().encode("utf-8")
        (self.sortie / table).write_bytes(octets)
        chemin = self.sortie / "cog.manifest.json"
        manifeste = json.loads(chemin.read_text(encoding="utf-8"))
        manifeste["sha256_sorties"][table] = hashlib.sha256(octets).hexdigest()
        chemin.write_text(json.dumps(manifeste, ensure_ascii=False), encoding="utf-8")

    def modifier_manifeste(self, fonction):
        chemin = self.sortie / "cog.manifest.json"
        manifeste = json.loads(chemin.read_text(encoding="utf-8"))
        fonction(manifeste)
        chemin.write_text(json.dumps(manifeste, ensure_ascii=False), encoding="utf-8")


class TestVerificationDuLot(Staging):
    def test_lot_valide(self):
        lot = cc.lire_lot(self.produire())
        self.assertEqual({m: len(v) for m, v in lot["communes"].items()}, {2024: 15, 2025: 14})
        self.assertEqual(len(lot["mouvements"]), 4)
        self.assertEqual(lot["extracted_at"], "2026-11-27T20:47:30Z")
        self.assertEqual(sorted(lot["sources"]), sorted(cc.ARTEFACTS))

    def test_table_modifiee_apres_coup_refusee(self):
        dossier = self.produire()
        csv_ = dossier / "commune_cog.csv"
        csv_.write_bytes(csv_.read_bytes().replace(b"Senconac", b"Senconax", 1))
        with self.assertRaisesRegex(cc.LotInvalide, "empreinte"):
            cc.lire_lot(dossier)

    def test_payload_falsifie_refuse(self):
        self.produire()
        lignes = self.lire("commune_cog.csv")
        lignes[0]["payload_sha256"] = "0" * 64
        self.reecrire("commune_cog.csv", lignes)
        with self.assertRaisesRegex(cc.LotInvalide, "payload_sha256"):
            cc.lire_lot(self.sortie)

    def test_lot_sans_une_des_cinq_sorties_refuse(self):
        self.produire()
        self.modifier_manifeste(lambda m: m["sources"].pop("ecarts_communes_2024_2025.csv"))
        with self.assertRaisesRegex(cc.LotInvalide, "cinq sorties"):
            cc.lire_lot(self.sortie)

    def test_ligne_liee_a_une_source_inconnue_refusee(self):
        self.produire()
        lignes = self.lire("mouvement_commune.csv")
        lignes[0]["sha256_source"] = "a" * 64
        self.reecrire("mouvement_commune.csv", lignes)
        with self.assertRaisesRegex(cc.LotInvalide, "source"):
            cc.lire_lot(self.sortie)

    def test_collecte_absente_refusee(self):
        self.produire()
        self.modifier_manifeste(lambda m: m["collecte"].pop("date_collecte_utc"))
        with self.assertRaisesRegex(cc.LotInvalide, "collecte"):
            cc.lire_lot(self.sortie)

    def test_controles_des_departements_et_des_ecarts(self):
        lot = cc.lire_lot(self.produire())
        departements = lot["controles"]["occitanie_departements_2025.csv"]
        self.assertEqual(departements["codes"], sorted(cc.OCCITANIE))
        self.assertEqual(len(departements["sha256_lignes"]), 64)
        ecarts = lot["controles"]["ecarts_communes_2024_2025.csv"]
        self.assertEqual(sum(ecarts["ecarts_par_statut"].values()), 2)

    def test_departement_manquant_refuse(self):
        self.produire()
        lignes = self.lire("departement_cog.csv")
        self.reecrire("departement_cog.csv", lignes[1:])
        self.modifier_manifeste(lambda m: [e.update(lignes=len(lignes) - 1) for e in m["entrees"]
                                           if e["fichier"] == "occitanie_departements_2025.csv"])
        with self.assertRaisesRegex(cc.LotInvalide, "départements"):
            cc.lire_lot(self.sortie)

    def test_ecarts_differents_du_recalcul_refuses(self):
        self.produire()
        self.modifier_manifeste(lambda m: [e.update(lignes=3) for e in m["entrees"]
                                           if e["fichier"] == "ecarts_communes_2024_2025.csv"])
        with self.assertRaisesRegex(cc.LotInvalide, "écarts"):
            cc.lire_lot(self.sortie)

    def test_lot_absent_refuse(self):
        with self.assertRaisesRegex(cc.LotInvalide, "illisible"):
            cc.lire_lot(self.racine / "inexistant")

    def test_scope_hash_distinct_par_source_et_stable(self):
        self.assertEqual(cc.scope_hash(cc.SOURCE_COMMUNES), cc.scope_hash(cc.SOURCE_COMMUNES))
        self.assertNotEqual(cc.scope_hash(cc.SOURCE_COMMUNES), cc.scope_hash(cc.SOURCE_MOUVEMENTS))


@unittest.skipUnless(BASE_DISPONIBLE, "base PostgreSQL de test non fournie (FEUX_TEST_DATABASE_URL, "
                                       "FEUX_MIGRATIONS_DIR, psycopg2) : tests d'intégration non exécutés")
class TestIntegrationPostgreSQL(Staging):
    def setUp(self):
        super().setUp()
        self.nom = "feux_c_" + uuid.uuid4().hex[:12]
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

    def forcer(self, table, requete):
        """Altère une table scellée en neutralisant ses triggers (base jetable uniquement)."""
        with psycopg2.connect(self.dsn) as c, c.cursor() as cur:
            cur.execute(f"ALTER TABLE {table} DISABLE TRIGGER USER")
            cur.execute(requete)
            self.assertEqual(cur.rowcount, 1, requete)
            cur.execute(f"ALTER TABLE {table} ENABLE TRIGGER USER")

    def instantane(self):
        """Contenu du dernier lot valide : DW, attestations, journaux et lot."""
        return [self.sql(r) for r in (
            "SELECT * FROM dw.dim_commune ORDER BY millesime_cog, code_insee",
            "SELECT * FROM dw.ref_commune_movement ORDER BY source_row_number",
            "SELECT * FROM infra.cog_artifact_validation ORDER BY artifact_name",
            "SELECT * FROM infra.load_journal WHERE status = 'RECONCILED' ORDER BY load_journal_sk",
            "SELECT * FROM infra.load_lot ORDER BY load_lot_sk")]

    def comptes(self):
        return {t: self.sql(f"SELECT count(*) FROM {t}")[0][0]
                for t in ("stg.cog_commune_snapshot", "stg.cog_commune_movement", "dw.dim_commune",
                          "dw.ref_commune_movement", "dw.dim_extraction", "infra.load_journal",
                          "infra.load_lot", "infra.load_lot_artifact", "infra.cog_artifact_validation")}

    # -- chaîne nominale -------------------------------------------------------------------

    def test_lot_complet_applique_en_une_transaction(self):
        r = cc.charger(self.produire(), self.dsn)
        self.assertEqual(r["statut"], "APPLIQUE", r)
        c = self.comptes()
        self.assertEqual((c["stg.cog_commune_snapshot"], c["dw.dim_commune"]), (29, 29))
        self.assertEqual((c["stg.cog_commune_movement"], c["dw.ref_commune_movement"]), (4, 4))
        self.assertEqual((c["infra.load_lot"], c["infra.load_lot_artifact"], c["dw.dim_extraction"]), (1, 5, 5))
        self.assertEqual(c["infra.cog_artifact_validation"], 2)
        self.assertEqual(self.sql("SELECT status FROM infra.load_lot"), [("APPLIED",)])
        self.assertEqual(self.sql("SELECT status, count(*) FROM infra.load_journal GROUP BY 1"), [("RECONCILED", 5)])

    def test_artefacts_departements_et_ecarts_attestes_sans_chargement_dimensionnel(self):
        cc.charger(self.produire(), self.dsn)
        lignes = self.sql("SELECT a.artifact_name, a.target_table, a.row_count, j.status, j.expected_rows, "
                          "v.source_row_count, rtrim(v.output_sha256) = rtrim(a.output_sha256), "
                          "rtrim(v.manifest_sha256) = rtrim(l.manifest_sha256) "
                          "FROM infra.load_lot_artifact a JOIN infra.load_lot l USING (load_lot_sk) "
                          "JOIN infra.load_journal j ON j.extraction_sk = a.extraction_sk "
                          "AND j.target_table = a.target_table "
                          "LEFT JOIN infra.cog_artifact_validation v ON v.extraction_sk = a.extraction_sk "
                          "ORDER BY 1")
        par_nom = {x[0]: x[1:] for x in lignes}
        attestation = "infra.cog_artifact_validation"
        self.assertEqual(par_nom["occitanie_departements_2025.csv"],
                         (attestation, 13, "RECONCILED", 1, 13, True, True))
        self.assertEqual(par_nom["ecarts_communes_2024_2025.csv"],
                         (attestation, 2, "RECONCILED", 1, 2, True, True))
        self.assertEqual(par_nom["occitanie_communes_2024.csv"][:4], ("dw.dim_commune", 15, "RECONCILED", 15))
        self.assertEqual(par_nom["mouvements_communes_2024_2025.csv"][:4],
                         ("dw.ref_commune_movement", 4, "RECONCILED", 4))
        preuve = self.sql("SELECT validation_evidence FROM infra.cog_artifact_validation "
                          "WHERE artifact_name = 'occitanie_departements_2025.csv'")[0][0]
        self.assertEqual(preuve["codes"], sorted(cc.OCCITANIE))

    def test_codes_texte_millesimes_et_periodes_d_observation(self):
        cc.charger(self.produire(), self.dsn)
        lignes = self.sql("SELECT millesime_cog, code_insee, code_departement, observed_from::text, "
                          "observed_to::text, is_latest_observed, validity_evidence, business_valid_from "
                          "FROM dw.dim_commune WHERE code_insee IN ('09287', '09088') ORDER BY code_insee, millesime_cog")
        self.assertEqual(lignes, [(2024, "09088", "09", "2024-01-01", "2025-01-01", False, "snapshot_only", None),
                                  (2025, "09088", "09", "2025-01-01", None, True, "snapshot_only", None),
                                  (2024, "09287", "09", "2024-01-01", "2025-01-01", False, "snapshot_only", None)])

    def test_mouvements_gardent_date_d_effet_et_les_deux_extremites(self):
        cc.charger(self.produire(), self.dsn)
        lignes = self.sql("SELECT date_effect::text, mod, typecom_av, code_insee_av, typecom_ap, code_insee_ap "
                          "FROM dw.ref_commune_movement ORDER BY source_row_number")
        self.assertEqual(lignes[0], ("2025-01-01", "32", "COM", "09088", "COM", "09088"))
        self.assertEqual(sorted({x[4] for x in lignes}), ["COM", "COMD"])

    def test_extractions_identifiees_par_source_millesime_perimetre_et_sha_du_fichier(self):
        cc.charger(self.produire(), self.dsn)
        lignes = self.sql("SELECT s.source_code, x.source_year, x.scope_hash, x.file_sha256, x.extracted_at::text, "
                          "x.completeness_status FROM dw.dim_extraction x JOIN dw.dim_source s USING (source_sk) "
                          "ORDER BY 1, 2")
        self.assertEqual([(x[0], x[1]) for x in lignes], [(cc.SOURCE_COMMUNES, 2024), (cc.SOURCE_COMMUNES, 2025),
                                                          (cc.SOURCE_DEPARTEMENTS, 2025), (cc.SOURCE_ECARTS, 2025),
                                                          (cc.SOURCE_MOUVEMENTS, 2025)])
        self.assertEqual(lignes[0][3].strip(), hashlib.sha256(
            self.sortie.parent.joinpath("depot", "occitanie_communes_2024.csv").read_bytes()).hexdigest())
        self.assertEqual({x[4] for x in lignes}, {"2026-11-27 20:47:30+00"})  # collecte, pas la relance
        self.assertEqual({x[5] for x in lignes}, {"complete"})

    # -- rejeu, conflit, échec -------------------------------------------------------------

    def test_relance_identique_ne_reecrit_rien(self):
        dossier = self.produire()
        cc.charger(dossier, self.dsn)
        avant = self.comptes()
        lot = self.sql("SELECT load_lot_sk, applied_at FROM infra.load_lot")
        r = cc.charger(dossier, self.dsn)
        self.assertEqual(r["statut"], "DEJA_APPLIQUE", r)
        self.assertEqual(self.comptes(), avant)
        self.assertEqual(self.sql("SELECT load_lot_sk, applied_at FROM infra.load_lot"), lot)

    def test_contenu_different_sous_un_lot_deja_applique_bloque(self):
        dossier = self.produire()
        cc.charger(dossier, self.dsn)
        avant = self.comptes()
        lignes = self.lire("commune_cog.csv")
        cible = next(x for x in lignes if x["millesime"] == "2024" and x["code_commune"] == "09287")
        payload = json.loads(cible["source_payload"])
        payload["LIBELLE"] = "Senconax"
        cible["libelle"] = "Senconax"
        cible["source_payload"] = payload_canonique(payload)
        cible["payload_sha256"] = empreinte_payload(cible["source_payload"])
        self.reecrire("commune_cog.csv", lignes)
        r = cc.charger(dossier, self.dsn)
        self.assertEqual(r["statut"], "ECHEC", r)
        self.assertEqual(r["code"], "CONFLIT_DE_CONTENU")
        self.assertEqual(self.comptes()["dw.dim_commune"], avant["dw.dim_commune"])
        self.assertEqual(self.sql("SELECT libelle FROM dw.dim_commune WHERE code_insee = '09287'"), [("Senconac",)])

    def test_erreur_sur_la_derniere_attestation_annule_tout_et_journalise_les_cinq_cibles(self):
        dossier = self.produire()
        vrai = cc._attester

        def echouer(cur, artefact, *args):
            if artefact == cc.ARTEFACTS[4]:
                raise cc.Reconciliation("panne simulée sur la dernière attestation")
            return vrai(cur, artefact, *args)
        with mock.patch.object(cc, "_attester", side_effect=echouer):
            r = cc.charger(dossier, self.dsn)
        self.assertEqual((r["statut"], r["code"]), ("ECHEC", "RECONCILIATION_REFUSEE"), r)
        self.assertTrue(r["journal_echec"])
        c = self.comptes()
        for table in ("stg.cog_commune_snapshot", "stg.cog_commune_movement", "dw.dim_commune",
                      "dw.ref_commune_movement", "infra.load_lot", "infra.load_lot_artifact",
                      "infra.cog_artifact_validation"):
            self.assertEqual(c[table], 0, table)
        self.assertEqual(self.sql("SELECT status, error_code, count(*) FROM infra.load_journal GROUP BY 1, 2"),
                         [("FAILED", "RECONCILIATION_REFUSEE", 5)])
        # La reprise après correction aboutit sur les mêmes extractions.
        r = cc.charger(dossier, self.dsn)
        self.assertEqual(r["statut"], "APPLIQUE", r)
        self.assertEqual(self.comptes()["dw.dim_extraction"], 5)
        self.assertEqual(self.sql("SELECT status, count(*) FROM infra.load_journal GROUP BY 1"), [("RECONCILED", 5)])

    # -- rejeu : le contenu réellement en base est recomparé -------------------------------

    def rejeu_apres_alteration(self, table, requete, attendu):
        dossier = self.produire()
        self.assertEqual(cc.charger(dossier, self.dsn)["statut"], "APPLIQUE")
        self.forcer(table, requete)
        r = cc.charger(dossier, self.dsn)
        self.assertEqual((r["statut"], r.get("code")), ("ECHEC", "CONFLIT_DE_CONTENU"), r)
        self.assertIn(attendu, r["erreur"])
        self.assertFalse(r["journal_echec"])  # un journal RECONCILED n'est jamais réécrit

    def test_rejeu_detecte_une_commune_alteree_dans_le_dw(self):
        self.rejeu_apres_alteration(
            "dw.dim_commune", "UPDATE dw.dim_commune SET libelle = 'Altérée' "
            "WHERE code_insee = '09287' AND millesime_cog = 2024", "dw.dim_commune")

    def test_rejeu_detecte_une_commune_supprimee_du_dw(self):
        self.rejeu_apres_alteration(
            "dw.dim_commune", "DELETE FROM dw.dim_commune WHERE code_insee = '09287'", "dw.dim_commune")

    def test_rejeu_detecte_une_periode_d_observation_alteree(self):
        self.rejeu_apres_alteration(
            "dw.dim_commune", "UPDATE dw.dim_commune SET observed_to = DATE '2024-06-01' "
            "WHERE code_insee = '09287' AND millesime_cog = 2024", "dw.dim_commune")

    def test_rejeu_detecte_un_mouvement_altere_dans_le_dw(self):
        self.rejeu_apres_alteration(
            "dw.ref_commune_movement", "UPDATE dw.ref_commune_movement SET libelle_ap = 'Altéré' "
            "WHERE source_row_number = (SELECT min(source_row_number) FROM dw.ref_commune_movement)",
            "dw.ref_commune_movement")

    def test_rejeu_detecte_une_attestation_alteree(self):
        self.rejeu_apres_alteration(
            "infra.cog_artifact_validation", "UPDATE infra.cog_artifact_validation SET source_row_count = 12 "
            "WHERE artifact_name = 'occitanie_departements_2025.csv'", "infra.cog_artifact_validation")

    def test_rejeu_detecte_un_journal_qui_n_est_plus_reconcilie(self):
        self.rejeu_apres_alteration(
            "infra.load_journal", "UPDATE infra.load_journal SET status = 'FAILED' "
            "WHERE target_table = 'dw.ref_commune_movement'", "infra.load_journal")

    # -- conservation du dernier lot valide ------------------------------------------------

    def test_nouveau_manifeste_sur_un_lot_applique_est_refuse_et_l_ancien_conserve(self):
        dossier = self.produire()
        cc.charger(dossier, self.dsn)
        avant = self.instantane()
        self.modifier_manifeste(lambda m: m.update(sha256_manifeste_source="a" * 64))
        r = cc.charger(dossier, self.dsn)
        self.assertEqual((r["statut"], r.get("code")), ("ECHEC", "CONFLIT_DE_CONTENU"), r)
        self.assertIn("déjà appliqué", r["erreur"])
        self.assertEqual(self.instantane(), avant)

    def test_fichier_source_corrige_est_refuse_et_l_ancien_lot_conserve(self):
        dossier = self.produire()
        cc.charger(dossier, self.dsn)
        avant = self.instantane()
        nom, empreinte = "occitanie_communes_2025.csv", "b" * 64
        lignes = self.lire("commune_cog.csv")
        for x in lignes:
            if x["fichier_source"] == nom:
                payload = json.loads(x["source_payload"])
                payload["sha256_source"] = x["sha256_source"] = empreinte
                x["source_payload"] = payload_canonique(payload)
                x["payload_sha256"] = empreinte_payload(x["source_payload"])
        self.reecrire("commune_cog.csv", lignes)

        def corriger(m):
            m["sources"][nom] = empreinte
            m["sha256_manifeste_source"] = "c" * 64
            for e in m["entrees"]:
                if e["fichier"] == nom:
                    e["sha256"] = empreinte
        self.modifier_manifeste(corriger)
        r = cc.charger(dossier, self.dsn)
        self.assertEqual((r["statut"], r.get("code")), ("ECHEC", "CONFLIT_DE_CONTENU"), r)
        self.assertEqual(self.instantane(), avant)

    def test_application_impossible_sans_lot_conforme(self):
        """La base elle-même refuse d'appliquer un snapshot hors lot (garde de la migration 013)."""
        cc.charger(self.produire(), self.dsn)
        with psycopg2.connect(self.dsn) as c, c.cursor() as cur:
            cur.execute("SELECT extraction_sk FROM dw.dim_extraction x JOIN dw.dim_source s USING (source_sk) "
                        "WHERE x.source_year = 2025 AND s.source_code = %s", (cc.SOURCE_COMMUNES,))
            sk = cur.fetchone()[0]
        with self.assertRaises(psycopg2.Error):
            with psycopg2.connect(self.dsn) as c, c.cursor() as cur:
                cur.execute("SELECT dw.apply_commune_snapshot(%s)", (sk,))

    def test_ligne_de_commande(self):
        from scripts.charger_cog_postgresql import main
        dossier = self.produire()
        with mock.patch.dict(os.environ, {"DATABASE_URL": self.dsn}):
            self.assertEqual(main([str(dossier)]), 0)
            self.assertEqual(main([str(dossier)]), 0)  # rejeu
        with mock.patch.dict(os.environ, {"DATABASE_URL": ""}):
            self.assertEqual(main([str(dossier)]), 1)


if __name__ == "__main__":
    unittest.main()
