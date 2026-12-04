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

PLAN = {"regles": [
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
        self.plan = self.depot.parent / (self.depot.name + "-plan.json")
        self.plan.write_text(json.dumps(PLAN), encoding="utf-8")
        self.addCleanup(self.plan.unlink, missing_ok=True)

    def ecrire(self, relatif, contenu):
        chemin = self.depot / relatif
        chemin.parent.mkdir(parents=True, exist_ok=True)
        chemin.write_bytes(contenu.encode("utf-8"))

    def lignes(self):
        return {x["chemin"]: x for x in inventorier(self.depot, "main", "source", PLAN)}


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
        plan = {"regles": PLAN["regles"][:2]}
        with self.assertRaisesRegex(ValueError, "non classé.*archives/x.zip"):
            inventorier(self.depot, "main", "source", plan)

    def test_fichier_classe_deux_fois_refuse(self):
        plan = {"regles": [*PLAN["regles"], {"motif": "donnees/*", "lot": "L9",
                                             "decision": "REPRENDRE", "raison": "doublon"}]}
        with self.assertRaisesRegex(ValueError, "plusieurs règles.*donnees/a.csv"):
            inventorier(self.depot, "main", "source", plan)

    def test_regle_sans_effet_signalee(self):
        plan = {"regles": [*PLAN["regles"], {"motif": "inexistant/*", "lot": "L3",
                                             "decision": "EXCLURE", "raison": "x"}]}
        with self.assertRaisesRegex(ValueError, "aucun fichier.*inexistant"):
            inventorier(self.depot, "main", "source", plan)

    def test_decision_ou_raison_invalide_refusee(self):
        for regle in ({"motif": "*", "lot": "L1", "decision": "PEUT-ETRE", "raison": "x"},
                      {"motif": "*", "lot": "L1", "decision": "REPRENDRE", "raison": ""}):
            with self.subTest(regle=regle), self.assertRaises(ValueError):
                inventorier(self.depot, "main", "source", {"regles": [regle]})


class TestVerificationDeBranche(Base):
    def lot(self, nom="lot"):
        git(self.depot, "checkout", "-q", "-b", nom, "main")

    def verifier(self, nom="lot"):
        return verifier_branche(self.depot, "main", "source", PLAN, nom)

    def valider(self, message="lot"):
        git(self.depot, "add", "-A")
        git(self.depot, "commit", "-q", "-m", message)

    def test_branche_conforme(self):
        self.lot()
        git(self.depot, "checkout", "source", "--", "donnees/a.csv")
        self.ecrire("NOTE.md", "nouveau fichier propre au lot\n")
        self.valider()
        self.assertEqual(self.verifier(), [])

    def test_blob_altere_detecte(self):
        self.lot()
        self.ecrire("donnees/a.csv", "autre contenu\n")
        self.valider()
        self.assertTrue(any("altéré" in p and "donnees/a.csv" in p for p in self.verifier()))

    def test_fichier_exclu_detecte(self):
        self.lot()
        git(self.depot, "checkout", "source", "--", "archives/x.zip")
        self.valider()
        self.assertTrue(any("EXCLURE" in p and "archives/x.zip" in p for p in self.verifier()))

    def test_fichier_adapte_peut_differer_mais_est_signale(self):
        self.lot()
        self.ecrire("docs/fiche.md", "fiche\nencadré d'intégration\n")
        self.valider()
        self.assertEqual(self.verifier(), [])

    def test_ligne_de_commande(self):
        self.lot()
        git(self.depot, "checkout", "source", "--", "donnees/a.csv")
        self.valider()
        sortie = self.depot.parent / (self.depot.name + "-inventaire.csv")
        self.addCleanup(sortie.unlink, missing_ok=True)
        with contextlib.redirect_stdout(io.StringIO()):
            code = main(["--depot", str(self.depot), "--base", "main", "--source", "source",
                         "--plan", str(self.plan), "--sortie", str(sortie), "--verifier-branche", "lot"])
        self.assertEqual(code, 0)
        with sortie.open(encoding="utf-8", newline="") as f:
            self.assertEqual(len(list(csv.DictReader(f))), 4)
        self.assertNotIn(b"\r", sortie.read_bytes())
        self.assertNotIn(self.depot.name, sortie.read_text(encoding="utf-8"))

    def test_ligne_de_commande_code_1_si_probleme(self):
        self.lot()
        self.ecrire("donnees/a.csv", "autre\n")
        self.valider()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            code = main(["--depot", str(self.depot), "--base", "main", "--source", "source",
                         "--plan", str(self.plan), "--verifier-branche", "lot"])
        self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()
