"""Inventaire du découpage d'une PR (#37, #12) : classement exhaustif, blobs, auteurs.
Dépôt Git temporaire et synthétique."""
import contextlib
import csv
import io
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts.inventorier_decoupage import inventorier, main, verifier_branche

REGLES = {"regles": [
    {"motif": "donnees/*", "lot": "L1", "decision": "REPRENDRE", "raison": "licence vérifiée"},
    {"motif": "docs/*", "lot": "L1", "decision": "ADAPTER", "raison": "encadré d'intégration"},
    {"motif": "archives/*", "lot": "L2", "decision": "EXCLURE", "raison": "droits incertains"},
    {"motif": ".github/workflows/*", "lot": "-", "decision": "EXCLURE", "raison": "workflows risqués"},
]}


def git(depot, *args, auteur="Alice", **env):
    environnement = {**os.environ, "GIT_AUTHOR_NAME": auteur, "GIT_AUTHOR_EMAIL": f"{auteur}@example.invalid",
                     "GIT_COMMITTER_NAME": auteur, "GIT_COMMITTER_EMAIL": f"{auteur}@example.invalid", **env}
    r = subprocess.run(["git", "-C", str(depot), "-c", "core.autocrlf=false", *args],
                       capture_output=True, text=True, encoding="utf-8", env=environnement)
    assert r.returncode == 0, r.stderr
    return r.stdout.strip()


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.depot = Path(tmp.name)
        git(self.depot, "init", "-q", "-b", "main")
        self.ecrire("README.md", "base\n")
        git(self.depot, "add", "-A")
        git(self.depot, "commit", "-q", "-m", "base")
        git(self.depot, "checkout", "-q", "-b", "source")
        self.ecrire("donnees/a.csv", "a,b\n1,2\n")
        self.ecrire("docs/fiche.md", "fiche\n")
        git(self.depot, "add", "-A")
        git(self.depot, "commit", "-q", "-m", "ajout", auteur="Alice")
        self.ecrire("archives/x.zip", "zip\n")
        self.ecrire(".github/workflows/collecte.yml", "on: push\n")
        self.ecrire("donnees/a.csv", "a,b\n1,2\n3,4\n")
        git(self.depot, "add", "-A")
        git(self.depot, "commit", "-q", "-m", "suite", auteur="Bob")
        self.contenu_plan = {"base_sha": git(self.depot, "rev-parse", "main"),
                             "source_sha": git(self.depot, "rev-parse", "source"),
                             "lots": {"L1": {"autorises": ["NOTE.md"]}}, **REGLES}
        self.plan = self.depot.parent / (self.depot.name + "-plan.json")
        self.plan.write_text(json.dumps(self.contenu_plan), encoding="utf-8")
        self.addCleanup(self.plan.unlink, missing_ok=True)

    def ecrire(self, relatif, contenu):
        chemin = self.depot / relatif
        chemin.parent.mkdir(parents=True, exist_ok=True)
        chemin.write_bytes(contenu.encode("utf-8"))

    def avec(self, **champs):
        return {**self.contenu_plan, **champs}

    def lignes(self):
        return {x["chemin"]: x for x in inventorier(self.depot, self.contenu_plan)}


class TestInventaire(Base):
    def test_chaque_fichier_est_classe_avec_son_blob_et_sa_taille(self):
        lignes = self.lignes()
        self.assertEqual(sorted(lignes), [".github/workflows/collecte.yml", "archives/x.zip", "docs/fiche.md", "donnees/a.csv"])
        blob = git(self.depot, "rev-parse", "source:donnees/a.csv")
        self.assertEqual(lignes["donnees/a.csv"]["blob_source"], blob)
        self.assertEqual(lignes["donnees/a.csv"]["octets"], "12")
        self.assertEqual((lignes["donnees/a.csv"]["lot"], lignes["donnees/a.csv"]["decision"]),
                         ("L1", "REPRENDRE"))

    def test_auteurs_et_dernier_commit_conserves(self):
        a = self.lignes()["donnees/a.csv"]
        self.assertEqual(a["auteurs"], "Alice|Bob")
        self.assertEqual(a["commit_source"], git(self.depot, "log", "-1", "--format=%H", "source", "--", "donnees/a.csv"))
        self.assertEqual(self.lignes()["docs/fiche.md"]["auteurs"], "Alice")

    def test_fichier_non_classe_refuse(self):
        plan = self.avec(regles=REGLES["regles"][:2])
        with self.assertRaisesRegex(ValueError, "non classé.*archives/x.zip"):
            inventorier(self.depot, plan)

    def test_fichier_classe_deux_fois_refuse(self):
        plan = self.avec(regles=[*REGLES["regles"], {"motif": "donnees/*", "lot": "L9",
                                                     "decision": "REPRENDRE", "raison": "doublon"}])
        with self.assertRaisesRegex(ValueError, "plusieurs règles.*donnees/a.csv"):
            inventorier(self.depot, plan)

    def test_regle_sans_effet_signalee(self):
        plan = self.avec(regles=[*REGLES["regles"], {"motif": "inexistant/*", "lot": "L3",
                                                     "decision": "EXCLURE", "raison": "x"}])
        with self.assertRaisesRegex(ValueError, "aucun fichier.*inexistant"):
            inventorier(self.depot, plan)

    def test_decision_ou_raison_invalide_refusee(self):
        for regle in ({"motif": "*", "lot": "L1", "decision": "PEUT-ETRE", "raison": "x"},
                      {"motif": "*", "lot": "L1", "decision": "REPRENDRE", "raison": ""}):
            with self.subTest(regle=regle), self.assertRaises(ValueError):
                inventorier(self.depot, self.avec(regles=[regle]))


    def test_references_mouvantes_refusees(self):
        for champ, valeur in (("base_sha", "main"), ("source_sha", "source"), ("source_sha", None)):
            with self.subTest(champ=champ, valeur=valeur), self.assertRaisesRegex(ValueError, "SHA complet"):
                inventorier(self.depot, self.avec(**{champ: valeur}))

    def test_inventaire_inchange_quand_les_branches_avancent(self):
        avant = self.lignes()
        git(self.depot, "checkout", "-q", "source")
        self.ecrire("donnees/b.csv", "plus tard\n")
        git(self.depot, "add", "-A")
        git(self.depot, "commit", "-q", "-m", "après le gel")
        self.assertEqual(self.lignes(), avant)

    def test_suppression_par_la_source_signalee(self):
        git(self.depot, "checkout", "-q", "source")
        git(self.depot, "rm", "-q", "README.md")
        git(self.depot, "commit", "-q", "-m", "suppression")
        plan = self.avec(source_sha=git(self.depot, "rev-parse", "source"))
        with self.assertRaisesRegex(ValueError, "supprime.*README.md"):
            inventorier(self.depot, plan)


class TestVerificationDeBranche(Base):
    def lot(self, nom="lot"):
        git(self.depot, "checkout", "-q", "-b", nom, "main")

    def verifier(self, nom="lot", lot="L1", plan=None):
        return verifier_branche(self.depot, plan or self.contenu_plan, nom, lot, "main")

    def reprendre_le_lot(self):
        git(self.depot, "checkout", "source", "--", "donnees/a.csv", "docs/fiche.md")

    def valider(self, message="lot"):
        git(self.depot, "add", "-A")
        git(self.depot, "commit", "-q", "-m", message)

    def test_branche_conforme(self):
        self.lot()
        self.reprendre_le_lot()
        self.ecrire("NOTE.md", "fichier propre au lot, autorisé par le plan\n")
        self.valider()
        self.assertEqual(self.verifier(), [])

    def test_fichier_inconnu_hors_liste_autorisee_refuse(self):
        self.lot()
        self.reprendre_le_lot()
        self.ecrire("scripts/inconnu.py", "print()\n")
        self.valider()
        (probleme,) = self.verifier()
        self.assertIn("scripts/inconnu.py", probleme)
        self.assertIn("non autorisé", probleme)

    def test_fichier_attendu_manquant_signale(self):
        self.lot()
        git(self.depot, "checkout", "source", "--", "donnees/a.csv")
        self.valider()
        (probleme,) = self.verifier()
        self.assertIn("docs/fiche.md", probleme)
        self.assertIn("manquant", probleme)

    def test_fichier_repris_d_un_autre_lot_ne_suffit_pas(self):
        plan = self.avec(lots={"L1": {"autorises": []}, "L9": {"autorises": []}},
                         regles=[{**r, "lot": "L9"} if r["motif"] == "docs/*" else r for r in REGLES["regles"]])
        self.lot()
        git(self.depot, "checkout", "source", "--", "docs/fiche.md")
        self.valider()
        problemes = self.verifier(plan=plan)
        self.assertTrue(any("docs/fiche.md" in x and "lot L9" in x for x in problemes), problemes)
        self.assertTrue(any("donnees/a.csv" in x and "manquant" in x for x in problemes), problemes)

    def test_lot_inconnu_ou_sans_fichier_attendu_refuse(self):
        self.lot()
        self.reprendre_le_lot()
        self.valider()
        for lot in ("L7", "L2"):
            with self.subTest(lot=lot), self.assertRaisesRegex(ValueError, "lot"):
                self.verifier(lot=lot)

    def test_blob_altere_detecte(self):
        self.lot()
        self.reprendre_le_lot()
        self.ecrire("donnees/a.csv", "autre contenu\n")
        self.valider()
        self.assertTrue(any("altéré" in p and "donnees/a.csv" in p for p in self.verifier()))

    def test_fichier_exclu_detecte(self):
        self.lot()
        self.reprendre_le_lot()
        git(self.depot, "checkout", "source", "--", "archives/x.zip")
        self.valider()
        self.assertTrue(any("EXCLURE" in p and "archives/x.zip" in p for p in self.verifier()))

    def test_fichier_adapte_peut_differer(self):
        self.lot()
        self.reprendre_le_lot()
        self.ecrire("docs/fiche.md", "fiche\nencadré d'intégration\n")
        self.valider()
        self.assertEqual(self.verifier(), [])

    def test_avancee_de_main_fusionnee_dans_le_lot_sans_effet(self):
        self.lot()
        self.reprendre_le_lot()
        self.valider()
        git(self.depot, "checkout", "-q", "main")
        self.ecrire("AUTRE.md", "arrivé dans main après le gel\n")
        self.valider("main avance")
        git(self.depot, "checkout", "-q", "lot")
        git(self.depot, "merge", "-q", "--no-edit", "main")
        self.assertEqual(self.verifier(), [])

    def test_suppression_par_la_branche_signalee(self):
        self.lot()
        self.reprendre_le_lot()
        git(self.depot, "rm", "-q", "README.md")
        self.valider()
        self.assertTrue(any("README.md" in p and "supprimé" in p for p in self.verifier()))

    def appeler(self, *options):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return main(["--depot", str(self.depot), "--plan", str(self.plan), "--integration", "main", *options])

    def test_ligne_de_commande(self):
        self.lot()
        self.reprendre_le_lot()
        self.valider()
        sortie = self.depot.parent / (self.depot.name + "-inventaire.csv")
        self.addCleanup(sortie.unlink, missing_ok=True)
        self.assertEqual(self.appeler("--sortie", str(sortie), "--verifier-branche", "lot", "--lot", "L1"), 0)
        with sortie.open(encoding="utf-8", newline="") as f:
            self.assertEqual(len(list(csv.DictReader(f))), 4)
        self.assertNotIn(b"\r", sortie.read_bytes())
        self.assertNotIn(self.depot.name, sortie.read_text(encoding="utf-8"))

    def test_ligne_de_commande_exige_le_lot(self):
        self.lot()
        self.reprendre_le_lot()
        self.valider()
        self.assertEqual(self.appeler("--verifier-branche", "lot"), 1)

    def test_ligne_de_commande_code_1_si_probleme(self):
        self.lot()
        self.ecrire("donnees/a.csv", "autre\n")
        self.valider()
        self.assertEqual(self.appeler("--verifier-branche", "lot", "--lot", "L1"), 1)


if __name__ == "__main__":
    unittest.main()
