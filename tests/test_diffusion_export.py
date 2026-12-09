import os
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path
from scripts.recette.export_livraison import export, inventory

class DiffusionExportTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        old = Path.cwd()
        os.chdir(self.temp.name)
        self.addCleanup(os.chdir, old)
        subprocess.run(["git", "init", "-q"], check=True)
        subprocess.run(["git", "config", "user.email", "fixture@example.invalid"], check=True)
        subprocess.run(["git", "config", "user.name", "Fixture"], check=True)
        Path("meteo.txt").write_text("fixture synthétique", encoding="utf-8")
        Path("historique.ipynb").write_text("fixture exclue", encoding="utf-8")
        subprocess.run(["git", "add", "."], check=True)
        subprocess.run(["git", "commit", "-qm", "fixture"], check=True)
        self.sha = subprocess.check_output(["git", "rev-parse", "HEAD"]).decode().strip()
        self.manifest = {"commit": self.sha, "status": "REVUE_DIFFUSION_VALIDEE",
                         "reviewer": "fixture", "evidence": "test synthétique",
                         "entries": [{"path": p, "blob": v[2],
                                      "disposition": "INCLURE" if p == "meteo.txt" else "EXCLURE"}
                                     for p, v in inventory(self.sha).items()]}

    def test_only_explicit_reviewed_paths(self):
        self.assertEqual(export(self.sha, self.manifest, "out.zip"), 1)
        with zipfile.ZipFile("out.zip") as archive:
            self.assertEqual(archive.namelist(), ["meteo.txt"])
        with self.assertRaises(FileExistsError):
            export(self.sha, self.manifest, "out.zip")

    def test_unreviewed_manifest_rejected(self):
        self.manifest["status"] = "INVENTAIRE_NON_AUTORISANT"
        with self.assertRaises(ValueError):
            export(self.sha, self.manifest, "out.zip")
        self.assertFalse(Path("out.zip").exists())

    def test_missing_path_rejected(self):
        self.manifest["entries"].pop()
        with self.assertRaises(ValueError):
            export(self.sha, self.manifest, "out.zip")

    def test_changed_blob_rejected(self):
        self.manifest["entries"][0]["blob"] = "0" * 40
        with self.assertRaises(ValueError):
            export(self.sha, self.manifest, "out.zip")

    def test_denied_notebook_even_if_marked_include(self):
        for row in self.manifest["entries"]:
            row["disposition"] = "INCLURE"
        with self.assertRaises(ValueError):
            export(self.sha, self.manifest, "out.zip")

if __name__ == "__main__":
    unittest.main()
