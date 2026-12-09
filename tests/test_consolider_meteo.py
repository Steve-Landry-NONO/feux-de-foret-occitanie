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

    def test_numero_de_ligne_source_et_code_departement_brut_conserves(self):
        # Contrat de chargement : source_row_number et code_departement_source (zéros initiaux inclus).
        self.consolider([self.entree])
        ligne = [x for x in self.table() if x["departement"] == "01" and x["echeance"] == "J+1"][0]
        self.assertEqual((ligne["num_dep_source"], ligne["source_row_number"]), ("1", "3"))
        autre = [x for x in self.table() if x["departement"] == "31" and x["echeance"] == "J+2"][0]
        self.assertEqual((autre["num_dep_source"], autre["source_row_number"]), ("31", "2"))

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


def manifeste_mdf(dossier, entrees):
    """Manifeste de collecte MDF (format « extractions ») : {chemin d'archive: année}."""
    chemin = Path(dossier) / "manifest_mdf.json"
    chemin.write_text(json.dumps({"schema_version": 1, "extractions": [
        {"annee_archive": annee, "sha256": hashlib.sha256(Path(c).read_bytes()).hexdigest(),
         "fichier": Path(c).name, "date_collecte_utc": "2026-11-19T11:03:18+00:00",
         "url_ressource_stable": f"https://exemple.invalide/{annee}",
         "licence_catalogue": "Licence Ouverte / Open Licence 2.0"}
        for c, annee in entrees.items()]}), encoding="utf-8")
    return chemin


class TestContratDeChargementSql(Base):
    """Interface avec l'entrepôt (#39) : source_year, source_row_number, source_payload."""

    def consolider_avec(self, entrees):
        manifeste = manifeste_mdf(self.depot, entrees)
        return consolider(list(entrees), self.sortie, self.zone, manifeste)

    def test_source_year_vient_du_manifeste_et_non_du_nom_de_fichier(self):
        r = self.consolider_avec({self.entree: "2031"})
        self.assertEqual(r["statut"], "ECRIT", r)
        self.assertEqual({x["source_year"] for x in self.table()}, {"2031"})
        e = self.manifeste()["entrees"][0]
        self.assertEqual((e["source_year"], e["date_collecte_utc"]),
                         (2031, "2026-11-19T11:03:18+00:00"))
        self.assertEqual(e["source_uri"], "https://exemple.invalide/2031")

    def test_sans_manifeste_l_annee_reste_vide_et_n_est_pas_devinee(self):
        self.consolider([self.entree])
        self.assertEqual({x["source_year"] for x in self.table()}, {""})
        self.assertFalse(self.manifeste()["entrees"][0].get("source_year"))

    def test_archive_absente_du_manifeste_refusee(self):
        autre = self.charger("mdf_autre.csv.gz", [LIGNE.format(dep="31", j1=1, j2=1)])
        manifeste = manifeste_mdf(self.depot, {self.entree: "2024"})
        r = consolider([self.entree, autre], self.sortie, self.zone, manifeste)
        self.assertEqual(r["statut"], "ECHEC")
        self.assertTrue(any("absente du manifeste" in m for m in r["motifs"]), r["motifs"])
        self.assertFalse((self.sortie / "prevision_meteo.csv").exists())

    def test_annee_de_manifeste_invalide_refusee(self):
        for annee in ("abc", "20245", ""):
            r = self.consolider_avec({self.entree: annee})
            self.assertEqual(r["statut"], "ECHEC", annee)
            self.assertTrue(any("annee_archive" in m for m in r["motifs"]), r["motifs"])

    def test_manifeste_illisible_refuse(self):
        faux = self.depot / "faux.json"
        faux.write_text("{pas du json", encoding="utf-8")
        r = consolider([self.entree], self.sortie, self.zone, faux)
        self.assertEqual(r["statut"], "ECHEC")
        self.assertTrue(any("manifeste" in m for m in r["motifs"]))

    def test_meme_numero_de_ligne_pour_les_deux_echeances(self):
        self.consolider_avec({self.entree: "2024"})
        paires = {}
        for x in self.table():
            paires.setdefault((x["departement"], x["date_reference"]), set()).add(x["source_row_number"])
        self.assertTrue(all(len(v) == 1 for v in paires.values()), paires)
        self.assertNotIn("ligne_source", self.table()[0])

    def test_payload_canonique_des_valeurs_originales(self):
        self.consolider_avec({self.entree: "2024"})
        ligne = [x for x in self.table() if x["departement"] == "01" and x["echeance"] == "J+2"][0]
        attendu = {"date": "2024-06-03T16:00:00Z", "num_dep": "1", "niveau_j1": "1", "niveau_j2": "4",
                   "nom_dep": "Test", "fichier_source": "mdf_2024.csv.gz",
                   "sha256_source": hashlib.sha256(self.entree.read_bytes()).hexdigest()}
        self.assertEqual(json.loads(ligne["source_payload"]), attendu)
        canonique = json.dumps(attendu, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        self.assertEqual(ligne["source_payload"], canonique)
        self.assertEqual(ligne["payload_sha256"], hashlib.sha256(canonique.encode("utf-8")).hexdigest())

    def test_payload_identique_pour_les_deux_echeances_de_la_meme_ligne(self):
        self.consolider_avec({self.entree: "2024"})
        j1 = [x for x in self.table() if x["departement"] == "31" and x["echeance"] == "J+1"][0]
        j2 = [x for x in self.table() if x["departement"] == "31" and x["echeance"] == "J+2"][0]
        self.assertEqual((j1["source_payload"], j1["payload_sha256"]),
                         (j2["source_payload"], j2["payload_sha256"]))

    def test_perimetre_sql_explicite_sur_les_13_departements_et_donnees_nationales_conservees(self):
        self.consolider_avec({self.entree: "2024"})
        m = self.manifeste()
        self.assertEqual(m["perimetre_sql"]["departements"],
                         "09 11 12 30 31 32 34 46 48 65 66 81 82".split())
        self.assertEqual(m["perimetre_sql"]["lignes_dans_le_perimetre"], 2)  # 31 × 2 échéances
        self.assertEqual(m["perimetre_sql"]["lignes_hors_perimetre"], 2)     # 01 × 2 échéances
        self.assertIn("01", {x["departement"] for x in self.table()})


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


class BaseTexte(Base):
    def charger_texte(self, nom, texte):
        """Archive brute dont le contenu exact est choisi (fichiers malformés)."""
        fichier = self.depot / nom
        fichier.write_bytes(gzip.compress(texte.encode("utf-8")))
        empreinte = hashlib.sha256(fichier.read_bytes()).hexdigest()
        return self.zone / ingerer(fichier, SOURCE, self.zone, empreinte)["chemin_brut"]

    def motifs(self, brute):
        r = self.consolider([brute])
        self.assertEqual(r["statut"], "ECHEC", r)
        return " ".join(r["motifs"])


class TestEntreesInvalides(BaseTexte):
    def test_lot_sans_fichier_refuse(self):
        r = self.consolider([])
        self.assertEqual(r["statut"], "ECHEC")
        self.assertIn("aucun fichier", " ".join(r["motifs"]))

    def test_archive_vide_ou_sans_ligne_de_donnees_refusee(self):
        self.assertIn("vide", self.motifs(self.charger_texte("a.csv.gz", "")))
        self.assertIn("aucune ligne", self.motifs(self.charger_texte("b.csv.gz", ENTETE_2024 + "\n")))
        self.assertFalse((self.sortie / "prevision_meteo.csv").exists())

    def test_en_tetes_invalides_refuses(self):
        ligne = "2024-06-03T16:00:00Z,31,1,1,Test\n"
        cas = {"colonne manquante": "date,num_dep,niveau_j1,nom_dep\n" + ligne,
               "colonne dupliquée": "date,num_dep,niveau_j1,niveau_j1,niveau_j2\n" + ligne,
               "aucune colonne attendue": "a,b,c\n" + ligne}
        for nom, texte in cas.items():
            with self.subTest(nom):
                self.assertIn("en-tête", self.motifs(self.charger_texte(f"{abs(hash(nom))}.csv.gz", texte)))

    def test_ligne_csv_malformee_rejetee_avec_son_numero(self):
        texte = ENTETE_2024 + "\n2024-06-03T16:00:00Z,31,1,1,Test\n2024-06-03T16:00:00Z,75,1,1,Test,en trop\n"
        self.motifs(self.charger_texte("m.csv.gz", texte))
        rejet = [x for x in self.rejets()["rejets"] if x["champ"] == "ligne"][0]
        self.assertEqual(rejet["ligne"], 3)
        self.assertIn("colonnes", rejet["motif"])

    def test_ligne_trop_courte_rejetee(self):
        texte = ENTETE_2024 + "\n2024-06-03T16:00:00Z,31,1,1,Test\n2024-06-03T16:00:00Z,75,1\n"
        self.motifs(self.charger_texte("c.csv.gz", texte))
        self.assertIn("ligne", {x["champ"] for x in self.rejets()["rejets"]})

    def test_guillemet_non_ferme_refuse_sans_exception(self):
        texte = ENTETE_2024 + '\n2024-06-03T16:00:00Z,31,1,1,"Test\n'
        r = self.consolider([self.charger_texte("q.csv.gz", texte)])
        self.assertEqual(r["statut"], "ECHEC")

    def test_codes_departementaux_invalides_rejetes(self):
        for code in ("ZZ", "99", "20", "971", "", "3A", "100"):
            with self.subTest(code=code):
                texte = ENTETE_2024 + f"\n2024-06-03T16:00:00Z,31,1,1,Test\n2024-06-03T16:00:00Z,{code},1,1,Test\n"
                self.motifs(self.charger_texte(f"d{abs(hash(code))}.csv.gz", texte))
                rejet = [x for x in self.rejets()["rejets"] if x["champ"] == "num_dep"]
                self.assertEqual([x["valeur"] for x in rejet], [code])

    def test_codes_corses_et_codes_a_un_chiffre_acceptes(self):
        texte = ENTETE_2024 + "".join(f"\n2024-06-03T16:00:00Z,{c},1,1,T" for c in ("31", "2A", "2b", "7", "95"))
        self.assertEqual(self.consolider([self.charger_texte("ok.csv.gz", texte)])["statut"], "ECRIT")
        self.assertEqual({x["departement"] for x in self.table()}, {"31", "2A", "2B", "07", "95"})


class TestCouvertureEtLacunes(BaseTexte):
    def test_departement_sans_une_date_que_les_autres_ont_bloque(self):
        texte = ENTETE_2024 + "\n".join([
            "", "2024-06-03T16:00:00Z,31,1,1,T", "2024-06-04T16:00:00Z,31,1,1,T",
            "2024-06-03T16:00:00Z,75,1,1,T"])
        motif = self.motifs(self.charger_texte("c.csv.gz", texte))
        self.assertIn("couverture", motif)
        self.assertIn("75", motif)
        self.assertFalse((self.sortie / "prevision_meteo.csv").exists())

    def test_couverture_complete_acceptee(self):
        texte = ENTETE_2024 + "\n".join([
            "", "2024-06-03T16:00:00Z,31,1,1,T", "2024-06-04T16:00:00Z,31,1,1,T",
            "2024-06-03T16:00:00Z,75,1,1,T", "2024-06-04T16:00:00Z,75,2,1,T"])
        self.assertEqual(self.consolider([self.charger_texte("c.csv.gz", texte)])["statut"], "ECRIT")

    def test_lacune_calendaire_signalee_sans_bloquer_et_jamais_comblee(self):
        texte = ENTETE_2024 + "\n".join([
            "", "2024-06-03T16:00:00Z,31,1,1,T", "2024-06-04T16:00:00Z,31,1,1,T",
            "2024-06-08T16:00:00Z,31,2,2,T"])
        self.assertEqual(self.consolider([self.charger_texte("l.csv.gz", texte)])["statut"], "ECRIT")
        m = self.manifeste()["metriques"]
        self.assertEqual(m["lacunes_calendaires"], [{"du": "2024-06-05", "au": "2024-06-07", "jours": 3}])
        self.assertEqual(m["periodes_couvertes"], [{"du": "2024-06-03", "au": "2024-06-04"},
                                                   {"du": "2024-06-08", "au": "2024-06-08"}])
        self.assertEqual(len(self.table()), 6, "aucune ligne n'est inventée pour combler la lacune")

    def test_aucune_lacune_dans_une_periode_continue(self):
        self.consolider([self.entree])
        self.assertEqual(self.manifeste()["metriques"]["lacunes_calendaires"], [])


class TestGrainHistoriqueEtDates(BaseTexte):
    def test_deux_versions_de_prevision_pour_un_meme_jour_de_validite_sont_conservees(self):
        a = self.charger_texte("v1.csv.gz", ENTETE_2024 + "\n2024-06-03T14:00:00Z,31,1,2,T\n")
        b = self.charger_texte("v2.csv.gz", ENTETE_2024 + "\n2024-06-03T16:00:00Z,31,3,4,T\n")
        self.assertEqual(self.consolider([a, b])["statut"], "ECRIT")
        lignes = [x for x in self.table() if x["echeance"] == "J+1"]
        self.assertEqual([(x["horodatage_reference_utc"], x["niveau"]) for x in lignes],
                         [("2024-06-03T14:00:00Z", "1"), ("2024-06-03T16:00:00Z", "3")])
        self.assertEqual({x["date_validite_calculee"] for x in lignes}, {"2024-06-04"})
        self.assertEqual(self.manifeste()["metriques"]["jours_de_validite_a_versions_multiples"], 2)
        self.assertEqual(self.manifeste()["cle"], ["departement", "horodatage_reference_utc", "echeance"])

    def test_versions_independantes_de_l_ordre_des_entrees(self):
        a = self.charger_texte("v1.csv.gz", ENTETE_2024 + "\n2024-06-03T14:00:00Z,31,1,2,T\n")
        b = self.charger_texte("v2.csv.gz", ENTETE_2024 + "\n2024-06-03T16:00:00Z,31,3,4,T\n")
        self.consolider([a, b])
        premier = (self.sortie / "prevision_meteo.csv").read_bytes()
        self.consolider([b, a])
        self.assertEqual((self.sortie / "prevision_meteo.csv").read_bytes(), premier)

    def test_meme_prevision_dans_deux_extractions_bloque_meme_si_identique(self):
        a = self.charger_texte("v1.csv.gz", ENTETE_2024 + "\n2024-06-03T16:00:00Z,31,1,2,T\n")
        b = self.charger_texte("v2.csv.gz", ENTETE_2024 + "\n2024-06-03T16:00:00Z,31,1,2,T\n")
        r = self.consolider([a, b])
        self.assertEqual(r["statut"], "ECHEC")
        self.assertIn("doublon", " ".join(r["motifs"]))

    def test_horodatage_utc_conserve_et_heures_utc_publiees(self):
        a = self.charger_texte("h.csv.gz", ENTETE_2024 + "\n2024-06-03T14:00:00Z,31,1,2,T\n")
        self.consolider([a])
        self.assertEqual(self.table()[0]["horodatage_reference_utc"], "2024-06-03T14:00:00Z")
        self.assertEqual(self.manifeste()["metriques"]["heures_utc"], {"14": 1})
        self.assertEqual(self.manifeste()["metriques"]["horodatages_apres_22h_utc"], 0)

    def test_horodatage_tardif_signale_car_la_date_civile_de_paris_peut_differer(self):
        a = self.charger_texte("t.csv.gz", ENTETE_2024 + "\n2024-06-03T23:30:00Z,31,1,2,T\n")
        self.consolider([a])
        self.assertEqual(self.table()[0]["date_reference"], "2024-06-03", "la date de référence reste la date UTC")
        self.assertEqual(self.manifeste()["metriques"]["horodatages_apres_22h_utc"], 1)
        self.assertIn("Europe/Paris", " ".join(self.manifeste()["hypotheses"]))


class TestPublicationGroupee(Base):
    NOMS = ("prevision_meteo.csv", "prevision_meteo.manifest.json")

    def lot_a(self):
        self.consolider([self.entree])
        return self.figer()

    def lot_b(self):
        return self.charger("mdf_2025.csv.gz", ["2025-06-03T16:00:00Z,31,4,4,Test"])

    def echouer_sur_le_manifeste(self):
        from unittest import mock
        reel = __import__("os").replace

        def remplacer(src, dst, *a, **k):
            if str(dst).endswith("prevision_meteo.manifest.json") and str(src).endswith(".nouveau"):
                raise OSError("coupure simulée à la deuxième écriture")
            return reel(src, dst, *a, **k)
        return mock.patch("os.replace", side_effect=remplacer)

    def restes(self):
        return sorted(p.name for p in self.sortie.iterdir() if p.name.endswith((".nouveau", ".precedent")))

    def test_echec_a_la_deuxieme_ecriture_conserve_le_dernier_lot_valide(self):
        valide = self.lot_a()
        with self.echouer_sur_le_manifeste():
            with self.assertRaises(OSError):
                self.consolider([self.entree, self.lot_b()])
        self.assertEqual(self.figer(), valide, "table et manifeste identiques au dernier lot valide")
        self.assertEqual(self.restes(), [])
        self.assertFalse((self.sortie / ".verrou").exists())
        self.assertEqual(self.consolider([self.entree])["statut"], "INCHANGE")

    def test_echec_de_la_premiere_publication_ne_laisse_ni_table_ni_manifeste(self):
        with self.echouer_sur_le_manifeste():
            with self.assertRaises(OSError):
                self.consolider([self.entree])
        self.assertEqual(self.figer(), {})
        self.assertEqual(self.restes(), [])

    def test_apres_l_echec_la_relance_publie_le_nouveau_lot(self):
        self.lot_a()
        lot_b = self.lot_b()
        with self.echouer_sur_le_manifeste():
            with self.assertRaises(OSError):
                self.consolider([self.entree, lot_b])
        self.assertEqual(self.consolider([self.entree, lot_b])["statut"], "ECRIT")
        self.assertEqual(self.manifeste()["lignes_sortie"], 6)

    def test_les_deux_fichiers_sont_toujours_coherents_entre_eux(self):
        self.lot_a()
        self.consolider([self.entree, self.lot_b()])
        self.assertEqual(self.manifeste()["sha256_sortie"],
                         hashlib.sha256((self.sortie / self.NOMS[0]).read_bytes()).hexdigest())

    def test_reprise_apres_arret_entre_les_deux_remplacements(self):
        valide = self.lot_a()
        # Etat laissé par un arrêt brutal : table remplacée, manifeste ancien, sauvegardes présentes.
        for nom in self.NOMS:
            (self.sortie / (nom + ".precedent")).write_bytes(valide[nom])
        (self.sortie / self.NOMS[0]).write_bytes(b"table incomplete du nouveau lot\n")
        self.assertEqual(self.consolider([self.entree])["statut"], "INCHANGE")
        self.assertEqual(self.figer(), valide)
        self.assertEqual(self.restes(), [])

    def test_reprise_apres_arret_apres_les_deux_remplacements_garde_le_nouveau_lot(self):
        self.lot_a()
        self.consolider([self.entree, self.lot_b()])
        nouveau = self.figer()
        for nom in self.NOMS:
            (self.sortie / (nom + ".precedent")).write_bytes(b"ancienne version\n")
        self.assertEqual(self.consolider([self.entree, self.lot_b()])["statut"], "INCHANGE")
        self.assertEqual(self.figer(), nouveau)
        self.assertEqual(self.restes(), [])

    def test_fichiers_temporaires_orphelins_nettoyes(self):
        self.lot_a()
        (self.sortie / (self.NOMS[0] + ".nouveau")).write_bytes(b"reste d'une coupure")
        self.assertEqual(self.consolider([self.entree])["statut"], "INCHANGE")
        self.assertEqual(self.restes(), [])

    def test_sauvegarde_incomplete_avec_lot_incoherent_refuse_de_deviner(self):
        valide = self.lot_a()
        (self.sortie / (self.NOMS[0] + ".precedent")).write_bytes(valide[self.NOMS[0]])  # une seule sauvegarde
        (self.sortie / self.NOMS[1]).write_bytes(b"{}\n")
        with self.assertRaisesRegex(ValueError, "intervention manuelle"):
            self.consolider([self.entree])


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
