"""Consolidation météo (#15) : grain, déterminisme, porte de qualité. Données synthétiques."""
import contextlib
import csv
import gzip
import hashlib
import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.consolider_meteo import consolider, main

ENTETE_2024 = "date,num_dep,niveau_j1,niveau_j2,nom_dep"
LIGNE = "2024-06-03T16:00:00Z,{dep},{j1},{j2},Test"


def archive(dossier, nom, lignes, entete=ENTETE_2024, sep=","):
    chemin = Path(dossier) / nom
    texte = "\n".join([entete, *lignes]).replace(",", sep) + "\n"
    chemin.write_bytes(gzip.compress(texte.encode("utf-8")))
    return chemin


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.racine = Path(tmp.name)
        self.sortie = self.racine / "sortie"
        self.entree = archive(self.racine, "mdf_2024.csv.gz", [
            LIGNE.format(dep="31", j1=3, j2=2),
            LIGNE.format(dep="1", j1=1, j2=4),
        ])

    def table(self):
        with (self.sortie / "prevision_meteo.csv").open(encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))

    def manifeste(self):
        return json.loads((self.sortie / "prevision_meteo.manifest.json")
                          .read_text(encoding="utf-8"))


class TestTransformation(Base):
    def test_une_ligne_source_donne_une_ligne_par_echeance(self):
        r = consolider([self.entree], self.sortie)
        self.assertEqual(r["statut"], "ECRIT")
        ligne = [x for x in self.table() if x["departement"] == "31"]
        self.assertEqual([(x["echeance"], x["niveau"], x["date_validite_calculee"]) for x in ligne],
                         [("J+1", "3", "2024-06-04"), ("J+2", "2", "2024-06-05")])
        self.assertEqual(len(self.table()), 4)

    def test_code_a_un_chiffre_complete_et_departement_hors_occitanie_conserve(self):
        archive(self.racine, "mdf_2024.csv.gz", [
            LIGNE.format(dep="31", j1=1, j2=1), LIGNE.format(dep="9", j1=2, j2=2),
            LIGNE.format(dep="75", j1=1, j2=1)])
        consolider([self.entree], self.sortie)
        self.assertEqual({x["departement"] for x in self.table()}, {"31", "09", "75"})

    def test_alias_de_colonne_et_separateur_point_virgule(self):
        entree = archive(self.racine, "mdf_2026.csv.gz", [LIGNE.format(dep="31", j1=2, j2=3)],
                         entete="date,num_dep,niveau_j1,niveau_j2,dep_nom", sep=";")
        self.assertEqual(consolider([entree], self.sortie)["statut"], "ECRIT")
        self.assertEqual({x["niveau"] for x in self.table()}, {"2", "3"})

    def test_cles_primaires_uniques_et_table_triee(self):
        consolider([self.entree], self.sortie)
        cles = [(x["departement"], x["date_validite_calculee"], x["echeance"]) for x in self.table()]
        self.assertEqual(cles, sorted(cles))
        self.assertEqual(len(cles), len(set(cles)))


class TestLignageEtDeterminisme(Base):
    def test_relance_identique_ne_reecrit_rien(self):
        consolider([self.entree], self.sortie)
        avant = (self.sortie / "prevision_meteo.csv").stat().st_mtime_ns
        r = consolider([self.entree], self.sortie)
        self.assertEqual(r["statut"], "INCHANGE")
        self.assertEqual((self.sortie / "prevision_meteo.csv").stat().st_mtime_ns, avant)

    def test_sortie_independante_de_l_ordre_des_entrees(self):
        autre = archive(self.racine, "mdf_2025.csv.gz",
                        ["2025-06-03T16:00:00Z,31,4,4,Test"])
        consolider([self.entree, autre], self.sortie)
        premier = (self.sortie / "prevision_meteo.csv").read_bytes()
        consolider([autre, self.entree], self.sortie)
        self.assertEqual((self.sortie / "prevision_meteo.csv").read_bytes(), premier)

    def test_fins_de_ligne_lf_et_aucun_horodatage_d_execution(self):
        consolider([self.entree], self.sortie)
        self.assertNotIn(b"\r", (self.sortie / "prevision_meteo.csv").read_bytes())
        texte = (self.sortie / "prevision_meteo.manifest.json").read_text(encoding="utf-8")
        self.assertIsNone(re.search(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}", texte))

    def test_manifeste_relie_la_sortie_aux_empreintes_des_entrees(self):
        consolider([self.entree], self.sortie)
        m = self.manifeste()
        self.assertEqual(m["entrees"][0]["sha256"], hashlib.sha256(self.entree.read_bytes()).hexdigest())
        self.assertEqual((m["entrees"][0]["lignes"], m["lignes_sortie"]), (2, 4))
        self.assertEqual(m["sha256_sortie"],
                         hashlib.sha256((self.sortie / "prevision_meteo.csv").read_bytes()).hexdigest())
        self.assertIn("date_reference", " ".join(m["hypotheses"]))


class TestPorteDeQualite(Base):
    def figer(self):
        return {p.name: p.read_bytes() for p in self.sortie.iterdir()}

    def test_niveau_hors_domaine_bloque_et_conserve_la_derniere_version_valide(self):
        consolider([self.entree], self.sortie)
        valide = self.figer()
        mauvais = archive(self.racine, "mdf_2025.csv.gz", ["2025-06-03T16:00:00Z,31,5,1,Test"])
        r = consolider([mauvais], self.sortie)
        self.assertEqual(r["statut"], "ECHEC")
        self.assertIn("MDF-05", " ".join(r["motifs"]))
        self.assertEqual(self.figer(), valide)

    def test_niveau_hors_domaine_hors_occitanie_bloque_aussi(self):
        # Les contrôles MDF ne portent que sur l'Occitanie, la table garde tous les départements.
        consolider([self.entree], self.sortie)
        valide = self.figer()
        mauvais = archive(self.racine, "mdf_2025.csv.gz", [
            "2025-06-03T16:00:00Z,31,1,1,Test", "2025-06-03T16:00:00Z,75,9,1,Test"])
        r = consolider([mauvais], self.sortie)
        self.assertEqual(r["statut"], "ECHEC")
        self.assertIn("hors domaine", " ".join(r["motifs"]))
        self.assertEqual(self.figer(), valide)

    def test_echec_sans_version_precedente_n_ecrit_rien(self):
        mauvais = archive(self.racine, "mdf_2025.csv.gz", ["2025-06-03T16:00:00Z,31,0,1,Test"])
        self.assertEqual(consolider([mauvais], self.sortie)["statut"], "ECHEC")
        self.assertFalse(self.sortie.exists())

    def test_meme_cle_dans_deux_fichiers_bloque(self):
        double = archive(self.racine, "mdf_bis.csv.gz", [LIGNE.format(dep="31", j1=1, j2=1)])
        r = consolider([self.entree, double], self.sortie)
        self.assertEqual(r["statut"], "ECHEC")
        self.assertIn("doublon", " ".join(r["motifs"]))

    def test_copie_brute_dont_le_dossier_n_est_pas_l_empreinte_bloque(self):
        faux = self.racine / ("0" * 64)
        faux.mkdir()
        copie = faux / "mdf_2024.csv.gz"
        copie.write_bytes(self.entree.read_bytes())
        r = consolider([copie], self.sortie)
        self.assertEqual(r["statut"], "ECHEC")
        self.assertIn("empreinte", " ".join(r["motifs"]))

    def test_fichier_illisible_bloque_sans_exception(self):
        corrompu = self.racine / "mdf_x.csv.gz"
        corrompu.write_bytes(b"pas du gzip")
        self.assertEqual(consolider([corrompu], self.sortie)["statut"], "ECHEC")


class TestLigneDeCommande(Base):
    def lancer(self, *fichiers):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return main([*map(str, fichiers), "--sortie", str(self.sortie)])

    def test_lancement_direct_du_script_depuis_la_racine_et_depuis_ailleurs(self):
        racine = Path(__file__).resolve().parents[1]
        for cwd in (racine, self.racine):
            with self.subTest(cwd=cwd.name):
                r = subprocess.run([sys.executable, str(racine / "scripts" / "consolider_meteo.py"),
                                    str(self.entree), "--sortie", str(self.sortie)],
                                   cwd=cwd, capture_output=True, text=True, encoding="utf-8")
                self.assertEqual(r.returncode, 0, r.stderr)

    def test_codes_de_sortie(self):
        self.assertEqual(self.lancer(self.entree), 0)
        self.assertEqual(self.lancer(self.entree), 0)
        mauvais = archive(self.racine, "mdf_2025.csv.gz", ["2025-06-03T16:00:00Z,31,9,1,Test"])
        self.assertEqual(self.lancer(mauvais), 1)


if __name__ == "__main__":
    unittest.main()
