"""Couche brute (#15) : intégrité, idempotence, reprise et journal. Fichiers synthétiques."""
import contextlib
import hashlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from scripts.ingerer_brut import ingerer, lire_journal, main

CONTENU = b"date,num_dep\n2024-06-03,31\n"
EMPREINTE = hashlib.sha256(CONTENU).hexdigest()


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.racine = Path(tmp.name)
        self.zone = self.racine / "zone"
        self.fichier = self.racine / "mdf_2024.csv"
        self.fichier.write_bytes(CONTENU)
        self.copie = self.zone / "meteo" / EMPREINTE / "mdf_2024.csv"

    def charger(self, attendu=EMPREINTE):
        return ingerer(self.fichier, "meteo", self.zone, attendu)

    def statuts(self):
        return [ligne["statut"] for ligne in lire_journal(self.zone)]


class TestChargement(Base):
    def test_copie_a_l_identique_et_journalise(self):
        r = self.charger()
        self.assertEqual(self.copie.read_bytes(), CONTENU)
        self.assertEqual((r["statut"], r["integrite"]), ("CHARGE", "CONFORME"))
        self.assertEqual((r["sha256"], r["octets"]), (EMPREINTE, len(CONTENU)))
        self.assertEqual(r["chemin_brut"], f"meteo/{EMPREINTE}/mdf_2024.csv")
        self.assertEqual(lire_journal(self.zone), [r])

    def test_journal_sans_chemin_local(self):
        self.charger()
        texte = (self.zone / "_journal" / "chargements.jsonl").read_text(encoding="utf-8")
        self.assertNotIn(self.racine.name, texte)

    def test_relance_sans_effet_sur_les_donnees(self):
        self.charger()
        avant = self.copie.stat().st_mtime_ns
        r = self.charger()
        self.assertEqual(r["statut"], "DEJA_PRESENT")
        self.assertEqual(self.copie.stat().st_mtime_ns, avant)
        self.assertEqual(self.statuts(), ["CHARGE", "DEJA_PRESENT"])

    def test_nouvelle_version_conserve_l_ancienne(self):
        self.charger()
        self.fichier.write_bytes(CONTENU + b"2024-06-04,31\n")
        r = self.charger(attendu=None)
        self.assertEqual(r["statut"], "CHARGE")
        self.assertEqual(self.copie.read_bytes(), CONTENU)
        self.assertEqual(len(list((self.zone / "meteo").iterdir())), 2)

    def test_sans_empreinte_attendue_n_est_pas_declare_conforme(self):
        r = self.charger(attendu=None)
        self.assertEqual((r["statut"], r["integrite"]), ("CHARGE", "NON_CONTROLEE"))


class TestRefusEtEchecs(Base):
    def test_empreinte_differente_rejetee_sans_copie(self):
        r = self.charger(attendu="0" * 64)
        self.assertEqual((r["statut"], r["integrite"]), ("REJETE", "ECHEC"))
        self.assertFalse((self.zone / "meteo").exists())
        self.assertEqual(self.statuts(), ["REJETE"])

    def test_fichier_vide_rejete(self):
        self.fichier.write_bytes(b"")
        r = self.charger(attendu=None)
        self.assertEqual(r["statut"], "REJETE")
        self.assertFalse((self.zone / "meteo").exists())

    def test_fichier_absent_journalise_sans_valeur_inventee(self):
        self.fichier.unlink()
        r = self.charger()
        self.assertEqual(r["statut"], "ECHEC")
        self.assertIsNone(r["octets"])
        self.assertIsNone(r["sha256"])

    def test_copie_alteree_jamais_ecrasee(self):
        self.charger()
        self.copie.write_bytes(b"altere")
        r = self.charger()
        self.assertEqual(r["statut"], "ECHEC")
        self.assertEqual(self.copie.read_bytes(), b"altere")

    def test_coupure_pendant_l_ecriture_puis_relance(self):
        with mock.patch("scripts.ingerer_brut.os.replace", side_effect=OSError("coupure")):
            self.assertEqual(self.charger()["statut"], "ECHEC")
        self.assertFalse(self.copie.exists())
        self.assertEqual(list(self.copie.parent.iterdir()), [])
        self.assertEqual(self.charger()["statut"], "CHARGE")

    def test_reprise_si_copie_presente_sans_ligne_de_journal(self):
        self.copie.parent.mkdir(parents=True)
        self.copie.write_bytes(CONTENU)
        r = self.charger()
        self.assertEqual(r["statut"], "CHARGE")
        self.assertIn("reprise", r["motif"])

    def test_nom_de_source_hors_zone_refuse(self):
        for source in ("../ailleurs", "_journal", "Météo", ""):
            with self.subTest(source=source), self.assertRaises(ValueError):
                ingerer(self.fichier, source, self.zone, EMPREINTE)

    def test_journal_illisible_bloque_tout_chargement(self):
        journal = self.zone / "_journal" / "chargements.jsonl"
        journal.parent.mkdir(parents=True)
        journal.write_text('{"statut": "CHA\n', encoding="utf-8")  # ligne terminée mais illisible
        with self.assertRaises(ValueError):
            self.charger()
        self.assertFalse((self.zone / "meteo").exists())


class TestLigneDeCommande(Base):
    def lancer(self, *options):
        with contextlib.redirect_stdout(io.StringIO()) as sortie, \
                contextlib.redirect_stderr(io.StringIO()):
            code = main([str(self.fichier), "--source", "meteo",
                         "--zone", str(self.zone), *options])
        return code, sortie.getvalue()

    def manifeste(self, **entree):
        chemin = self.racine / "manifest.json"
        chemin.write_text(json.dumps({"extractions": [entree]}), encoding="utf-8")
        return str(chemin)

    def test_code_0_avec_manifeste_conforme_quel_que_soit_le_separateur(self):
        for chemin in ("datasets/x/mdf_2024.csv", "datasets\\x\\mdf_2024.csv", "mdf_2024.csv"):
            with self.subTest(chemin=chemin):
                code, sortie = self.lancer(
                    "--manifeste", self.manifeste(fichier=chemin, sha256=EMPREINTE))
                self.assertEqual(code, 0)
                self.assertEqual(json.loads(sortie)[0]["integrite"], "CONFORME")

    def test_code_2_sans_manifeste(self):
        self.assertEqual(self.lancer()[0], 2)

    def test_code_1_si_fichier_absent_du_manifeste(self):
        code, _ = self.lancer("--manifeste", self.manifeste(fichier="autre.csv", sha256=EMPREINTE))
        self.assertEqual(code, 1)
        self.assertEqual(self.statuts(), ["REJETE"])

    def test_code_1_si_manifeste_sans_empreinte(self):
        code, _ = self.lancer("--manifeste", self.manifeste(fichier="mdf_2024.csv"))
        self.assertEqual(code, 1)
        self.assertFalse((self.zone / "meteo").exists())

    def test_code_1_si_manifeste_illisible(self):
        code, _ = self.lancer("--manifeste", str(self.racine / "absent.json"))
        self.assertEqual(code, 1)
        self.assertFalse(self.zone.exists())


if __name__ == "__main__":
    unittest.main()
