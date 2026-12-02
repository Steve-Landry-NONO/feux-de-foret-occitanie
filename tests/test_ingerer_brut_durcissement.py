"""Couche brute (#15), durcissement de la PR #35 : schéma du journal, manifestes,
promotion, sérialisation, reprises, erreurs sans chemin personnel. Données synthétiques."""
import contextlib
import hashlib
import io
import json
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

from scripts.ingerer_brut import (VerrouPris, controler_promotion, ingerer, lire_journal,
                                  lire_manifeste, main)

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
        self.journal = self.zone / "_journal" / "chargements.jsonl"
        self.verrou = self.zone / "_journal" / ".verrou"

    def charger(self, attendu=EMPREINTE):
        return ingerer(self.fichier, "meteo", self.zone, attendu)

    def statuts(self):
        return [ligne["statut"] for ligne in lire_journal(self.zone)]

    def lancer(self, *argv):
        with contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            code = main([*map(str, argv)])
        return code, err.getvalue()


class TestSchemaDuJournal(Base):
    def remplacer_par(self, ligne):
        self.journal.write_text(json.dumps(ligne) + "\n", encoding="utf-8")

    def test_ligne_valide_relue(self):
        self.charger()
        self.assertEqual(len(lire_journal(self.zone)), 1)

    def test_json_valide_mais_schema_invalide_refuse(self):
        valide = self.charger()
        cas = [("statut", "INCONNU"), ("integrite", "PEUT-ETRE"), ("sha256", "abc"),
               ("octets", -1), ("octets", True), ("id_chargement", "x"),
               ("horodatage_utc", "hier"), ("source", "../x"), ("fichier", "a/b.csv"),
               ("chemin_brut", "../hors/zone"), ("chemin_brut", "/abs/x"),
               ("chemin_brut", "meteo\\x"), ("chemin_brut", "autre/x/mdf_2024.csv"),
               ("integrite", "ECHEC")]
        for champ, valeur in cas:
            with self.subTest(champ=champ, valeur=valeur):
                self.remplacer_par({**valide, champ: valeur})
                with self.assertRaises(ValueError) as e:
                    lire_journal(self.zone)
                self.assertIn("ligne 1", str(e.exception))

    def test_champ_manquant_ou_en_trop_refuse(self):
        valide = self.charger()
        for variante in ({k: v for k, v in valide.items() if k != "motif"},
                         {**valide, "extra": 1}, [1, 2], "texte"):
            with self.subTest(variante=str(variante)[:30]):
                self.remplacer_par(variante)
                with self.assertRaises(ValueError):
                    lire_journal(self.zone)

    def test_valeur_de_type_inattendu_dans_un_champ_leve_toujours_valueerror(self):
        # Une liste ou un objet ne doit jamais produire une autre exception (ex. TypeError
        # « unhashable » sur un test d'appartenance) : le refus doit rester propre.
        valide = self.charger()
        for champ in valide:
            for valeur in (["CHARGE"], {"a": 1}, 1.5, True):
                with self.subTest(champ=champ, valeur=valeur):
                    self.remplacer_par({**valide, champ: valeur})
                    with self.assertRaises(ValueError):
                        lire_journal(self.zone)

    def test_ligne_de_commande_refuse_proprement_un_journal_de_type_inattendu(self):
        valide = self.charger()
        self.remplacer_par({**valide, "statut": ["CHARGE"]})
        code, erreur = self.lancer(self.fichier, "--source", "meteo", "--zone", self.zone)
        self.assertEqual(code, 1)
        self.assertIn("journal ligne 1", erreur)
        self.assertNotIn("Traceback", erreur)

    def test_rejet_sans_motif_refuse(self):
        rejet = self.charger(attendu="0" * 64)
        self.remplacer_par({**rejet, "motif": None})
        with self.assertRaises(ValueError):
            lire_journal(self.zone)

    def test_journal_invalide_bloque_le_chargement_suivant(self):
        valide = self.charger()
        self.remplacer_par({**valide, "statut": "INCONNU"})
        with self.assertRaises(ValueError):
            self.charger()


class TestManifestes(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.chemin = Path(tmp.name) / "manifest.json"

    def lire(self, contenu):
        self.chemin.write_text(json.dumps(contenu), encoding="utf-8")
        return lire_manifeste(self.chemin)

    def test_extractions_conserve_le_format_existant(self):
        entree = {"fichier": "a\\b\\x.csv", "sha256": EMPREINTE}
        self.assertEqual(self.lire({"extractions": [entree]}), {"x.csv": EMPREINTE})

    def test_adaptateur_sorties_sha256_du_cog_insee(self):
        r = self.lire({"sorties_sha256": {"occitanie_communes_2025.csv": EMPREINTE.upper(),
                                          "autre.csv": "1" * 64}})
        self.assertEqual(r, {"occitanie_communes_2025.csv": EMPREINTE, "autre.csv": "1" * 64})

    def test_refus_des_manifestes_ambigus_ou_invalides(self):
        cas = {
            "les deux formats": {"extractions": [], "sorties_sha256": {}},
            "aucun format": {"autre": 1},
            "entree dupliquee": {"extractions": [{"fichier": "x.csv", "sha256": EMPREINTE},
                                                 {"fichier": "x.csv", "sha256": EMPREINTE}]},
            "meme nom, dossiers differents": {"extractions": [
                {"fichier": "a/x.csv", "sha256": EMPREINTE},
                {"fichier": "b/x.csv", "sha256": "1" * 64}]},
            "empreinte trop courte": {"extractions": [{"fichier": "x.csv", "sha256": "abc"}]},
            "empreinte non hexadecimale": {"extractions": [{"fichier": "x.csv", "sha256": "z" * 64}]},
            "empreinte non texte": {"extractions": [{"fichier": "x.csv", "sha256": 12}]},
            "nom vide": {"extractions": [{"fichier": "", "sha256": EMPREINTE}]},
            "entree non objet": {"extractions": ["x.csv"]},
            "extractions non liste": {"extractions": {"x.csv": EMPREINTE}},
            "sorties invalides": {"sorties_sha256": {"x.csv": "abc"}},
            "sorties non dictionnaire": {"sorties_sha256": [EMPREINTE]},
            "racine non objet": [EMPREINTE],
        }
        for nom, contenu in cas.items():
            with self.subTest(nom), self.assertRaises(ValueError):
                self.lire(contenu)

    def test_empreinte_absente_reste_possible_et_sera_rejetee_au_chargement(self):
        self.assertEqual(self.lire({"extractions": [{"fichier": "x.csv"}]}), {"x.csv": None})

    def test_json_illisible_leve_valueerror(self):
        self.chemin.write_text("{", encoding="utf-8")
        with self.assertRaises(ValueError):
            lire_manifeste(self.chemin)


class TestPromotionVersStaging(Base):
    def test_entree_conforme_promouvable(self):
        self.charger()
        self.assertEqual(controler_promotion(self.copie, self.zone), EMPREINTE)

    def test_entree_non_controlee_refusee(self):
        self.charger(attendu=None)
        with self.assertRaises(ValueError) as e:
            controler_promotion(self.copie, self.zone)
        self.assertIn("NON_CONTROLEE", str(e.exception))

    def test_entree_devenue_conforme_apres_rechargement_avec_manifeste(self):
        self.charger(attendu=None)
        self.charger()
        self.assertEqual(controler_promotion(self.copie, self.zone), EMPREINTE)

    def test_copie_alteree_refusee_meme_si_le_journal_dit_conforme(self):
        self.charger()
        self.copie.write_bytes(b"altere")
        with self.assertRaises(ValueError):
            controler_promotion(self.copie, self.zone)

    def test_fichier_hors_couche_brute_ou_sans_journal_refuse(self):
        with self.assertRaises(ValueError):
            controler_promotion(self.fichier, self.zone)
        self.charger()
        autre = self.zone / "meteo" / ("1" * 64) / "mdf_2024.csv"
        autre.parent.mkdir(parents=True)
        autre.write_bytes(CONTENU)
        with self.assertRaises(ValueError):
            controler_promotion(autre, self.zone)


class TestSerialisation(Base):
    def test_verrou_present_refuse_le_chargement_sans_rien_ecrire(self):
        self.verrou.parent.mkdir(parents=True)
        self.verrou.write_text("autre chargement", encoding="utf-8")
        with self.assertRaises(VerrouPris):
            self.charger()
        self.assertFalse((self.zone / "meteo").exists())
        self.assertFalse(self.journal.exists())
        self.assertTrue(self.verrou.exists(), "un verrou existant n'est jamais supprimé seul")

    def test_verrou_libere_apres_succes_et_apres_erreur(self):
        self.charger()
        self.assertFalse(self.verrou.exists())
        self.fichier.write_bytes(CONTENU + b"x")
        with mock.patch("scripts.ingerer_brut.os.replace", side_effect=OSError("coupure")):
            self.assertEqual(self.charger(attendu=None)["statut"], "ECHEC")
        self.assertFalse(self.verrou.exists())

    def test_chargements_simultanes_un_seul_charge(self):
        statuts, refus = [], []

        def tache():
            try:
                statuts.append(self.charger()["statut"])
            except VerrouPris:
                refus.append(1)
        fils = [threading.Thread(target=tache) for _ in range(8)]
        for f in fils:
            f.start()
        for f in fils:
            f.join()
        self.assertEqual(len(statuts) + len(refus), 8)
        self.assertEqual(statuts.count("CHARGE"), 1)
        self.assertEqual(len(lire_journal(self.zone)), len(statuts))

    def test_ligne_de_commande_code_1_si_verrou_pris_sans_chemin_personnel(self):
        self.verrou.parent.mkdir(parents=True)
        self.verrou.write_text("x", encoding="utf-8")
        code, erreur = self.lancer(self.fichier, "--source", "meteo", "--zone", self.zone)
        self.assertEqual(code, 1)
        self.assertIn("verrou", erreur)
        self.assertNotIn(self.racine.name, erreur)


class TestReprisesApresInterruption(Base):
    def test_coupure_entre_la_copie_et_le_journal(self):
        with mock.patch("scripts.ingerer_brut.json.dumps", side_effect=OSError("coupure")):
            with self.assertRaises(OSError):
                self.charger()
        self.assertTrue(self.copie.exists())
        self.assertFalse(self.verrou.exists())
        r = self.charger()
        self.assertEqual(r["statut"], "CHARGE")
        self.assertIn("reprise", r["motif"])

    def test_ligne_tronquee_en_fin_de_journal_isolee_puis_reprise(self):
        self.charger()
        with self.journal.open("a", encoding="utf-8") as f:
            f.write('{"id_chargement": "abc", "statut": "CHA')  # coupure en cours d'écriture
        self.assertEqual(self.charger()["statut"], "DEJA_PRESENT")
        self.assertEqual(self.statuts(), ["CHARGE", "DEJA_PRESENT"])
        fragment = (self.zone / "_journal" / "fragments_interrompus.txt").read_text(encoding="utf-8")
        self.assertIn('"id_chargement": "abc"', fragment)

    def test_ligne_corrompue_au_milieu_reste_bloquante(self):
        self.charger()
        contenu = self.journal.read_text(encoding="utf-8")
        self.journal.write_text('{"x": \n' + contenu, encoding="utf-8")
        with self.assertRaises(ValueError):
            self.charger()

    def test_relance_apres_rejet_puis_chargement_valide(self):
        self.assertEqual(self.charger(attendu="0" * 64)["statut"], "REJETE")
        self.assertEqual(self.charger()["statut"], "CHARGE")
        self.assertEqual(self.statuts(), ["REJETE", "CHARGE"])


class TestErreursSansCheminPersonnel(Base):
    def test_fichier_absent_motif_avec_le_seul_nom(self):
        self.fichier.unlink()
        r = self.charger()
        self.assertIn("mdf_2024.csv", r["motif"])
        self.assertNotIn(self.racine.name, r["motif"])

    def test_manifeste_absent_message_sans_chemin(self):
        code, erreur = self.lancer(self.fichier, "--source", "meteo", "--zone", self.zone,
                                   "--manifeste", self.racine / "absent.json")
        self.assertEqual(code, 1)
        self.assertNotIn(self.racine.name, erreur)

    def test_zone_impossible_a_creer_message_sans_chemin(self):
        code, erreur = self.lancer(self.fichier, "--source", "meteo",
                                   "--zone", self.fichier / "sous")
        self.assertEqual(code, 1)
        self.assertNotIn(self.racine.name, erreur)

    def test_manifeste_invalide_message_sans_chemin(self):
        manifeste = self.racine / "m.json"
        manifeste.write_text(json.dumps({"extractions": [{"fichier": "x", "sha256": "abc"}]}),
                             encoding="utf-8")
        code, erreur = self.lancer(self.fichier, "--source", "meteo", "--zone", self.zone,
                                   "--manifeste", manifeste)
        self.assertEqual(code, 1)
        self.assertNotIn(self.racine.name, erreur)
        self.assertFalse(self.zone.exists())


if __name__ == "__main__":
    unittest.main()
