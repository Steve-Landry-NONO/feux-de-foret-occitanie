"""Staging météo (#38, #15) : grain, provenance, porte de promotion, rejets, déterminisme.
Données synthétiques."""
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
import threading
import unittest
from pathlib import Path

from scripts.consolider_meteo import consolider, main
from scripts.ingerer_brut import VerrouPris, ingerer

ENTETE_2024 = "date,num_dep,niveau_j1,niveau_j2,nom_dep"
LIGNE = "2024-06-03T16:00:00Z,{dep},{j1},{j2},Test"
SOURCE = "meteo_des_forets"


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
        self.zone = self.racine / "brut"
        self.depot = self.racine / "depot"
        self.depot.mkdir()
        self.entree = self.charger("mdf_2024.csv.gz", [
            LIGNE.format(dep="31", j1=3, j2=2),
            LIGNE.format(dep="1", j1=1, j2=4),
        ])

    def charger(self, nom, lignes, conforme=True, **options):
        """Dépose une archive dans la couche brute et renvoie la copie brute."""
        fichier = archive(self.depot, nom, lignes, **options)
        attendu = hashlib.sha256(fichier.read_bytes()).hexdigest() if conforme else None
        return self.zone / ingerer(fichier, SOURCE, self.zone, attendu)["chemin_brut"]

    def consolider(self, fichiers):
        return consolider(fichiers, self.sortie, self.zone)

    def table(self):
        with (self.sortie / "prevision_meteo.csv").open(encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))

    def manifeste(self):
        return json.loads((self.sortie / "prevision_meteo.manifest.json")
                          .read_text(encoding="utf-8"))

    def rejets(self):
        return json.loads((self.sortie / "_rejets" / "dernier_rejet.json")
                          .read_text(encoding="utf-8"))

    def figer(self):
        return {p.name: p.read_bytes() for p in self.sortie.iterdir() if p.is_file()}


class TestTransformation(Base):
    def test_une_ligne_source_donne_une_ligne_par_echeance(self):
        r = self.consolider([self.entree])
        self.assertEqual(r["statut"], "ECRIT")
        ligne = [x for x in self.table() if x["departement"] == "31"]
        self.assertEqual([(x["echeance"], x["niveau"], x["date_validite_calculee"]) for x in ligne],
                         [("J+1", "3", "2024-06-04"), ("J+2", "2", "2024-06-05")])
        self.assertEqual(len(self.table()), 4)

    def test_code_a_un_chiffre_complete_et_departement_hors_occitanie_conserve(self):
        entree = self.charger("mdf_b.csv.gz", [
            LIGNE.format(dep="31", j1=1, j2=1), LIGNE.format(dep="9", j1=2, j2=2),
            LIGNE.format(dep="75", j1=1, j2=1)])
        self.consolider([entree])
        self.assertEqual({x["departement"] for x in self.table()}, {"31", "09", "75"})

    def test_alias_de_colonne_et_separateur_point_virgule(self):
        entree = self.charger("mdf_2026.csv.gz", [LIGNE.format(dep="31", j1=2, j2=3)],
                              entete="date,num_dep,niveau_j1,niveau_j2,dep_nom", sep=";")
        self.assertEqual(self.consolider([entree])["statut"], "ECRIT")
        self.assertEqual({x["niveau"] for x in self.table()}, {"2", "3"})

    def test_cles_primaires_uniques_et_table_triee(self):
        self.consolider([self.entree])
        cles = [(x["departement"], x["date_validite_calculee"], x["echeance"]) for x in self.table()]
        self.assertEqual(cles, sorted(cles))
        self.assertEqual(len(cles), len(set(cles)))


class TestProvenance(Base):
    def test_date_d_origine_et_extraction_conservees_a_cote_des_dates_calculees(self):
        entree = self.charger("mdf_o.csv.gz", ["2024-06-03T16:00:00+02:00,31,3,2,Test"])
        self.consolider([entree])
        ligne = self.table()[0]
        self.assertEqual(ligne["date_source"], "2024-06-03T16:00:00+02:00")
        self.assertEqual(ligne["horodatage_reference_utc"], "2024-06-03T14:00:00Z")
        self.assertEqual(ligne["sha256_source"], hashlib.sha256(entree.read_bytes()).hexdigest())
        self.assertEqual(ligne["fichier_source"], "mdf_o.csv.gz")

    def test_code_departement_reste_du_texte(self):
        entree = self.charger("mdf_c.csv.gz", [LIGNE.format(dep="31", j1=1, j2=1),
                                               LIGNE.format(dep="2A", j1=1, j2=1)])
        self.consolider([entree])
        self.assertIn("2A", {x["departement"] for x in self.table()})

    def test_manifeste_relie_la_sortie_aux_empreintes_des_entrees(self):
        self.consolider([self.entree])
        m = self.manifeste()
        self.assertEqual(m["entrees"][0]["sha256"], hashlib.sha256(self.entree.read_bytes()).hexdigest())
        self.assertEqual((m["entrees"][0]["lignes"], m["lignes_sortie"]), (2, 4))
        self.assertEqual(m["sha256_sortie"],
                         hashlib.sha256((self.sortie / "prevision_meteo.csv").read_bytes()).hexdigest())
        self.assertIn("date_reference", " ".join(m["hypotheses"]))

    def test_metriques_du_lot(self):
        self.consolider([self.entree])
        m = self.manifeste()["metriques"]
        self.assertEqual(m["lignes_source"], 2)
        self.assertEqual(m["lignes_sortie"], 4)
        self.assertEqual(m["departements"], 2)
        self.assertEqual((m["date_reference_min"], m["date_reference_max"]), ("2024-06-03", "2024-06-03"))
        self.assertEqual(m["niveaux"], {"J+1": {"1": 1, "2": 0, "3": 1, "4": 0},
                                        "J+2": {"1": 0, "2": 1, "3": 0, "4": 1}})


class TestDeterminisme(Base):
    def test_relance_identique_ne_reecrit_rien(self):
        self.consolider([self.entree])
        avant = (self.sortie / "prevision_meteo.csv").stat().st_mtime_ns
        r = self.consolider([self.entree])
        self.assertEqual(r["statut"], "INCHANGE")
        self.assertEqual((self.sortie / "prevision_meteo.csv").stat().st_mtime_ns, avant)

    def test_sortie_independante_de_l_ordre_des_entrees(self):
        autre = self.charger("mdf_2025.csv.gz", ["2025-06-03T16:00:00Z,31,4,4,Test"])
        self.consolider([self.entree, autre])
        premier = (self.sortie / "prevision_meteo.csv").read_bytes()
        self.consolider([autre, self.entree])
        self.assertEqual((self.sortie / "prevision_meteo.csv").read_bytes(), premier)

    def test_fins_de_ligne_lf_et_aucun_horodatage_d_execution(self):
        self.consolider([self.entree])
        self.assertNotIn(b"\r", (self.sortie / "prevision_meteo.csv").read_bytes())
        texte = (self.sortie / "prevision_meteo.manifest.json").read_text(encoding="utf-8")
        self.assertIsNone(re.search(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}", texte))


class TestPromotion(Base):
    def test_entree_non_controlee_refusee_et_rien_n_est_ecrit(self):
        brute = self.charger("mdf_nc.csv.gz", [LIGNE.format(dep="31", j1=1, j2=1)], conforme=False)
        r = self.consolider([brute])
        self.assertEqual(r["statut"], "ECHEC")
        self.assertIn("NON_CONTROLEE", " ".join(r["motifs"]))
        self.assertFalse((self.sortie / "prevision_meteo.csv").exists())

    def test_entree_non_controlee_ne_remplace_pas_le_dernier_lot_valide(self):
        self.consolider([self.entree])
        valide = self.figer()
        brute = self.charger("mdf_nc.csv.gz", [LIGNE.format(dep="31", j1=1, j2=1)], conforme=False)
        self.assertEqual(self.consolider([brute])["statut"], "ECHEC")
        self.assertEqual(self.figer(), valide)

    def test_fichier_hors_de_la_couche_brute_refuse(self):
        hors = archive(self.depot, "mdf_hors.csv.gz", [LIGNE.format(dep="31", j1=1, j2=1)])
        r = self.consolider([hors])
        self.assertEqual(r["statut"], "ECHEC")
        self.assertIn("couche brute", " ".join(r["motifs"]))

    def test_copie_brute_alteree_refusee(self):
        self.entree.write_bytes(gzip.compress(b"autre contenu"))
        r = self.consolider([self.entree])
        self.assertEqual(r["statut"], "ECHEC")
        self.assertIn("altérée", " ".join(r["motifs"]))

    def test_entree_devenue_conforme_apres_rechargement_est_acceptee(self):
        brute = self.charger("mdf_nc.csv.gz", [LIGNE.format(dep="31", j1=1, j2=1)], conforme=False)
        fichier = self.depot / "mdf_nc.csv.gz"
        ingerer(fichier, SOURCE, self.zone, hashlib.sha256(fichier.read_bytes()).hexdigest())
        self.assertEqual(self.consolider([brute])["statut"], "ECRIT")


class TestPorteDeQualiteEtRejets(Base):
    def test_niveau_hors_domaine_bloque_et_conserve_la_derniere_version_valide(self):
        self.consolider([self.entree])
        valide = self.figer()
        mauvais = self.charger("mdf_2025.csv.gz", ["2025-06-03T16:00:00Z,31,5,1,Test"])
        r = self.consolider([mauvais])
        self.assertEqual(r["statut"], "ECHEC")
        self.assertIn("MDF-05", " ".join(r["motifs"]))
        self.assertEqual(self.figer(), valide)

    def test_niveau_hors_domaine_hors_occitanie_bloque_et_est_liste_dans_les_rejets(self):
        self.consolider([self.entree])
        valide = self.figer()
        mauvais = self.charger("mdf_2025.csv.gz", [
            "2025-06-03T16:00:00Z,31,1,1,Test", "2025-06-03T16:00:00Z,75,9,1,Test"])
        r = self.consolider([mauvais])
        self.assertEqual(r["statut"], "ECHEC")
        self.assertEqual(self.figer(), valide)
        rejet = [x for x in self.rejets()["rejets"] if x["departement"] == "75"][0]
        self.assertEqual((rejet["champ"], rejet["valeur"], rejet["ligne"]), ("niveau_j1", "9", 3))
        self.assertEqual(rejet["fichier"], "mdf_2025.csv.gz")
        self.assertEqual(rejet["sha256"], hashlib.sha256(mauvais.read_bytes()).hexdigest())

    def test_niveau_absent_n_est_jamais_converti_en_zero(self):
        mauvais = self.charger("mdf_2025.csv.gz", [
            "2025-06-03T16:00:00Z,31,1,1,Test", "2025-06-03T16:00:00Z,75,,1,Test"])
        self.assertEqual(self.consolider([mauvais])["statut"], "ECHEC")
        self.assertFalse((self.sortie / "prevision_meteo.csv").exists())
        rejet = [x for x in self.rejets()["rejets"] if x["departement"] == "75"][0]
        self.assertEqual((rejet["champ"], rejet["valeur"]), ("niveau_j1", ""))
        self.assertIn("absent", rejet["motif"])

    def test_date_illisible_est_un_rejet_de_ligne_sans_exception(self):
        mauvais = self.charger("mdf_2025.csv.gz", [
            "2025-06-03T16:00:00Z,31,1,1,Test", "pas-une-date,75,1,1,Test"])
        self.assertEqual(self.consolider([mauvais])["statut"], "ECHEC")
        self.assertIn("date", {x["champ"] for x in self.rejets()["rejets"]})

    def test_rapport_de_rejets_deterministe_sans_chemin_ni_horodatage(self):
        mauvais = self.charger("mdf_2025.csv.gz", ["2025-06-03T16:00:00Z,75,9,1,Test"])
        self.consolider([mauvais])
        premier = (self.sortie / "_rejets" / "dernier_rejet.json").read_bytes()
        self.consolider([mauvais])
        self.assertEqual((self.sortie / "_rejets" / "dernier_rejet.json").read_bytes(), premier)
        texte = premier.decode("utf-8")
        self.assertNotIn(self.racine.name, texte)
        self.assertIsNone(re.search(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}", texte.replace("2025-06-03T16:00:00Z", "")))

    def test_le_rapport_de_rejets_disparait_apres_un_lot_valide(self):
        mauvais = self.charger("mdf_2025.csv.gz", ["2025-06-03T16:00:00Z,75,9,1,Test"])
        self.consolider([mauvais])
        self.assertTrue((self.sortie / "_rejets" / "dernier_rejet.json").exists())
        self.assertEqual(self.consolider([self.entree])["statut"], "ECRIT")
        self.assertFalse((self.sortie / "_rejets" / "dernier_rejet.json").exists())

    def test_echec_sans_version_precedente_n_ecrit_aucune_table(self):
        mauvais = self.charger("mdf_2025.csv.gz", ["2025-06-03T16:00:00Z,31,0,1,Test"])
        self.assertEqual(self.consolider([mauvais])["statut"], "ECHEC")
        self.assertFalse((self.sortie / "prevision_meteo.csv").exists())

    def test_meme_cle_dans_deux_fichiers_bloque(self):
        double = self.charger("mdf_bis.csv.gz", [LIGNE.format(dep="31", j1=1, j2=1)])
        r = self.consolider([self.entree, double])
        self.assertEqual(r["statut"], "ECHEC")
        self.assertIn("doublon", " ".join(r["motifs"]))

    def test_fichier_illisible_bloque_sans_exception(self):
        corrompu = self.depot / "mdf_x.csv.gz"
        corrompu.write_bytes(b"pas du gzip")
        brute = self.zone / ingerer(corrompu, SOURCE, self.zone,
                                    hashlib.sha256(b"pas du gzip").hexdigest())["chemin_brut"]
        self.assertEqual(self.consolider([brute])["statut"], "ECHEC")


class TestSerialisationDeLaPublication(Base):
    def test_verrou_present_refuse_la_publication_sans_rien_ecrire(self):
        self.sortie.mkdir()
        (self.sortie / ".verrou").write_text("autre exécution", encoding="utf-8")
        with self.assertRaises(VerrouPris):
            self.consolider([self.entree])
        self.assertEqual(sorted(p.name for p in self.sortie.iterdir()), [".verrou"])

    def test_verrou_libere_apres_succes_et_apres_refus_de_lot(self):
        self.assertEqual(self.consolider([self.entree])["statut"], "ECRIT")
        self.assertFalse((self.sortie / ".verrou").exists())
        mauvais = self.charger("mdf_2025.csv.gz", ["2025-06-03T16:00:00Z,75,9,1,Test"])
        self.assertEqual(self.consolider([mauvais])["statut"], "ECHEC")
        self.assertFalse((self.sortie / ".verrou").exists())

    def test_executions_simultanees_la_table_finale_reste_valide(self):
        statuts, refus = [], []

        def tache():
            try:
                statuts.append(self.consolider([self.entree])["statut"])
            except VerrouPris:
                refus.append(1)
        fils = [threading.Thread(target=tache) for _ in range(8)]
        for f in fils:
            f.start()
        for f in fils:
            f.join()
        self.assertEqual(len(statuts) + len(refus), 8)
        self.assertEqual(statuts.count("ECRIT"), 1)
        self.assertEqual(self.manifeste()["sha256_sortie"],
                         hashlib.sha256((self.sortie / "prevision_meteo.csv").read_bytes()).hexdigest())

    def test_ligne_de_commande_code_1_si_verrou_pris_sans_chemin_personnel(self):
        self.sortie.mkdir()
        (self.sortie / ".verrou").write_text("x", encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as err:
            code = main([str(self.entree), "--sortie", str(self.sortie), "--zone-brute", str(self.zone)])
        self.assertEqual(code, 1)
        self.assertIn("verrou", err.getvalue())
        self.assertNotIn(self.racine.name, err.getvalue())


class TestLigneDeCommande(Base):
    def lancer(self, *fichiers):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return main([*map(str, fichiers), "--sortie", str(self.sortie),
                         "--zone-brute", str(self.zone)])

    def test_lancement_direct_du_script_depuis_la_racine_et_depuis_ailleurs(self):
        racine = Path(__file__).resolve().parents[1]
        for cwd in (racine, self.racine):
            with self.subTest(cwd=cwd.name):
                r = subprocess.run([sys.executable, str(racine / "scripts" / "consolider_meteo.py"),
                                    str(self.entree), "--sortie", str(self.sortie),
                                    "--zone-brute", str(self.zone)],
                                   cwd=cwd, capture_output=True, text=True, encoding="utf-8")
                self.assertEqual(r.returncode, 0, r.stderr)

    def test_codes_de_sortie(self):
        self.assertEqual(self.lancer(self.entree), 0)
        self.assertEqual(self.lancer(self.entree), 0)
        mauvais = self.charger("mdf_2025.csv.gz", ["2025-06-03T16:00:00Z,31,9,1,Test"])
        self.assertEqual(self.lancer(mauvais), 1)

    def test_erreur_d_ecriture_sans_chemin_personnel(self):
        (self.sortie).write_text("je suis un fichier", encoding="utf-8")  # dossier de sortie impossible
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as err:
            code = main([str(self.entree), "--sortie", str(self.sortie / "sous"),
                         "--zone-brute", str(self.zone)])
        self.assertEqual(code, 1)
        self.assertNotIn(self.racine.name, err.getvalue())


if __name__ == "__main__":
    unittest.main()
