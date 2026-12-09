"""Staging INSEE COG (#38) : lot complet, promotion, codes texte, millésimes, mouvements,
publication groupée. Données synthétiques, aucun accès réseau."""
import csv
import hashlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from scripts.consolider_cog import consolider, main
from scripts.ingerer_brut import VerrouPris, ingerer, verrou_dossier

SOURCE = "insee_cog"
DEPARTEMENTS = "09 11 12 30 31 32 34 46 48 65 66 81 82".split()
COMMUNES_2024 = ("COM,DEP,REG,TYPECOM,LIBELLE,NCC\n"
                 + "".join(f"{d}001,{d},76,COM,Commune {d},COMMUNE {d}\n" for d in DEPARTEMENTS)
                 + "09088,09,76,COM,Caychax,CAYCHAX\n"
                 + "09287,09,76,COM,Senconac,SENCONAC\n")
COMMUNES_2025 = ("COM,DEP,REG,TYPECOM,LIBELLE,NCC\n"
                 + "".join(f"{d}001,{d},76,COM,Commune {d},COMMUNE {d}\n" for d in DEPARTEMENTS)
                 + "09088,09,76,COM,Caychax-et-Senconac,CAYCHAX ET SENCONAC\n")
DEPARTEMENTS_2025 = ("DEP,REG,LIBELLE,NCC\n"
                     + "".join(f"{d},76,Département {d},DEPARTEMENT {d}\n" for d in DEPARTEMENTS))
MOUVEMENTS = ("DATE_EFF,MOD,TYPECOM_AV,COM_AV,LIBELLE_AV,TYPECOM_AP,COM_AP,LIBELLE_AP\n"
              "2025-01-01,32,COM,09088,Caychax,COM,09088,Caychax-et-Senconac\n"
              "2025-01-01,32,COM,09088,Caychax,COMD,09088,Caychax\n"
              "2025-01-01,32,COM,09287,Senconac,COM,09088,Caychax-et-Senconac\n"
              "2025-01-01,32,COM,09287,Senconac,COMD,09287,Senconac\n")
ECARTS = ("COM,statut,libelle_2024,libelle_2025,dep_2024,dep_2025\n"
          "09088,attribut_modifie,Caychax,Caychax-et-Senconac,09,09\n"
          "09287,disparu,Senconac,,09,\n")
FICHIERS = {
    "occitanie_communes_2024.csv": COMMUNES_2024,
    "occitanie_communes_2025.csv": COMMUNES_2025,
    "occitanie_departements_2025.csv": DEPARTEMENTS_2025,
    "mouvements_communes_2024_2025.csv": MOUVEMENTS,
    "ecarts_communes_2024_2025.csv": ECARTS,
}


def compter(texte):
    lignes = list(csv.DictReader(io.StringIO(texte)))
    resultat = {}
    for ligne in lignes:
        resultat[ligne["DEP"]] = resultat.get(ligne["DEP"], 0) + 1
    return dict(sorted(resultat.items()))


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.racine = Path(tmp.name)
        self.zone = self.racine / "brut"
        self.depot = self.racine / "depot"
        self.depot.mkdir()
        self.sortie = self.racine / "sortie"
        self._manifeste = None

    @property
    def manifeste(self):
        """Lot conforme par défaut, préparé seulement si le test n'en impose pas un autre."""
        if self._manifeste is None:
            self._manifeste = self.preparer()
        return self._manifeste

    @manifeste.setter
    def manifeste(self, valeur):
        self._manifeste = valeur

    def preparer(self, remplacements=None, conforme=True, omettre=(), modifier_manifeste=None):
        """Écrit le lot dans le dépôt, l'ingère dans la couche brute, renvoie le manifeste."""
        textes = {**FICHIERS, **(remplacements or {})}
        octets = {nom: texte.encode("utf-8") for nom, texte in textes.items()}
        manifeste = {
            "producteur": "Insee",
            "date_collecte_utc": "2026-11-27T20:47:30Z",
            "licence_catalogue": "Licence Ouverte (fr-lo)",
            "communes_par_dep_2024": compter(FICHIERS["occitanie_communes_2024.csv"]),
            "communes_par_dep_2025": compter(FICHIERS["occitanie_communes_2025.csv"]),
            "sorties_sha256": {nom: hashlib.sha256(c).hexdigest() for nom, c in octets.items()},
        }
        if modifier_manifeste:
            modifier_manifeste(manifeste)
        chemin = self.depot / "manifest.json"
        chemin.write_text(json.dumps(manifeste, ensure_ascii=False, indent=2), encoding="utf-8")
        for nom, contenu in octets.items():
            if nom in omettre:
                continue
            fichier = self.depot / nom
            fichier.write_bytes(contenu)
            attendu = manifeste["sorties_sha256"].get(nom) if conforme else None
            ingerer(fichier, SOURCE, self.zone, attendu)
        return chemin

    def consolider(self):
        return consolider(self.manifeste, self.sortie, self.zone, SOURCE)

    def lire(self, nom):
        with (self.sortie / nom).open(encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))

    def manifeste_staging(self):
        return json.loads((self.sortie / "cog.manifest.json").read_text(encoding="utf-8"))

    def rejets(self):
        return json.loads((self.sortie / "_rejets" / "dernier_rejet.json").read_text(encoding="utf-8"))

    def figer(self):
        return {p.name: p.read_bytes() for p in self.sortie.iterdir() if p.is_file()}

    def assertRefus(self, fragment):
        r = self.consolider()
        self.assertEqual(r["statut"], "ECHEC", r)
        self.assertTrue(any(fragment in m for m in r["motifs"]), (fragment, r["motifs"]))
        self.assertFalse((self.sortie / "commune_cog.csv").exists())
        return r


class TestTables(Base):
    def test_lot_complet_publie_trois_tables_et_un_manifeste(self):
        r = self.consolider()
        self.assertEqual(r["statut"], "ECRIT", r)
        self.assertEqual(sorted(p.name for p in self.sortie.iterdir()),
                         ["cog.manifest.json", "commune_cog.csv", "departement_cog.csv",
                          "mouvement_commune.csv"])

    def test_communes_gardent_les_codes_texte_et_les_deux_millesimes(self):
        self.consolider()
        communes = self.lire("commune_cog.csv")
        self.assertEqual({x["millesime"] for x in communes}, {"2024", "2025"})
        self.assertEqual(len([x for x in communes if x["millesime"] == "2024"]), 15)
        self.assertEqual(len([x for x in communes if x["millesime"] == "2025"]), 14)
        ligne = next(x for x in communes if x["millesime"] == "2024" and x["code_commune"] == "09287")
        self.assertEqual((ligne["code_departement"], ligne["code_region"], ligne["type_commune"],
                          ligne["libelle"], ligne["nom_majuscule"]),
                         ("09", "76", "COM", "Senconac", "SENCONAC"))
        brut = (self.sortie / "commune_cog.csv").read_text(encoding="utf-8")
        self.assertIn("09287", brut)  # le zéro initial n'est jamais perdu

    def test_commune_disparue_reste_dans_son_millesime_et_n_est_pas_dans_le_suivant(self):
        self.consolider()
        communes = self.lire("commune_cog.csv")
        self.assertIn(("2024", "09287"), {(x["millesime"], x["code_commune"]) for x in communes})
        self.assertNotIn(("2025", "09287"), {(x["millesime"], x["code_commune"]) for x in communes})

    def test_departements_et_provenance_par_ligne(self):
        self.consolider()
        deps = self.lire("departement_cog.csv")
        self.assertEqual([x["code_departement"] for x in deps], sorted(DEPARTEMENTS))
        self.assertEqual({x["millesime"] for x in deps}, {"2025"})
        ligne = deps[0]
        self.assertEqual(ligne["fichier_source"], "occitanie_departements_2025.csv")
        self.assertEqual(ligne["sha256_source"],
                         hashlib.sha256(DEPARTEMENTS_2025.encode("utf-8")).hexdigest())
        self.assertEqual(ligne["source_row_number"], "2")

    def test_mouvements_gardent_date_d_effet_type_et_codes_avant_apres(self):
        self.consolider()
        mouvements = self.lire("mouvement_commune.csv")
        self.assertEqual(len(mouvements), 4)
        m = next(x for x in mouvements if x["code_avant"] == "09287" and x["type_apres"] == "COM")
        self.assertEqual((m["date_effet"], m["code_mouvement"], m["type_avant"], m["code_apres"],
                          m["libelle_avant"], m["libelle_apres"], m["millesime_avant"],
                          m["millesime_apres"]),
                         ("2025-01-01", "32", "COM", "09088", "Senconac",
                          "Caychax-et-Senconac", "2024", "2025"))

    def test_manifeste_staging_contient_lignage_empreintes_et_metriques(self):
        self.consolider()
        m = self.manifeste_staging()
        self.assertEqual(m["sources"], {
            nom: hashlib.sha256(texte.encode("utf-8")).hexdigest() for nom, texte in FICHIERS.items()})
        self.assertEqual(m["sha256_sorties"], {
            nom: hashlib.sha256((self.sortie / nom).read_bytes()).hexdigest()
            for nom in ("commune_cog.csv", "departement_cog.csv", "mouvement_commune.csv")})
        self.assertEqual(m["metriques"]["ecarts"], {"attribut_modifie": 1, "disparu": 1})
        self.assertEqual(m["metriques"]["communes"], {"2024": 15, "2025": 14})
        self.assertEqual(m["metriques"]["mouvements"], 4)
        self.assertEqual(m["sha256_manifeste_source"],
                         hashlib.sha256(self.manifeste.read_bytes()).hexdigest())
        self.assertTrue(any("non promu" in h or "déclaré" in h for h in m["hypotheses"]))

    def test_rejouer_ne_change_rien(self):
        self.consolider()
        avant = self.figer()
        r = self.consolider()
        self.assertEqual(r["statut"], "INCHANGE")
        self.assertEqual(self.figer(), avant)


class TestContratDeChargementSql(Base):
    """Interface avec l'entrepôt (#39) : payload canonique, numéro de ligne, collecte, effectifs."""

    def test_payload_canonique_des_valeurs_originales_de_chaque_table(self):
        self.consolider()
        sha = hashlib.sha256(COMMUNES_2024.encode("utf-8")).hexdigest()
        commune = next(x for x in self.lire("commune_cog.csv")
                       if x["millesime"] == "2024" and x["code_commune"] == "09287")
        attendu = {"COM": "09287", "DEP": "09", "REG": "76", "TYPECOM": "COM", "LIBELLE": "Senconac",
                   "NCC": "SENCONAC", "fichier_source": "occitanie_communes_2024.csv", "sha256_source": sha}
        self.assertEqual(json.loads(commune["source_payload"]), attendu)
        canonique = json.dumps(attendu, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        self.assertEqual(commune["source_payload"], canonique)
        self.assertEqual(commune["payload_sha256"], hashlib.sha256(canonique.encode("utf-8")).hexdigest())
        for table in ("departement_cog.csv", "mouvement_commune.csv"):
            ligne = self.lire(table)[0]
            self.assertEqual(ligne["payload_sha256"],
                             hashlib.sha256(ligne["source_payload"].encode("utf-8")).hexdigest())
            self.assertNotIn("ligne_source", ligne)

    def test_payload_des_mouvements_distinct_pour_chaque_relation(self):
        self.consolider()
        hachages = [x["payload_sha256"] for x in self.lire("mouvement_commune.csv")]
        self.assertEqual(len(hachages), len(set(hachages)))

    def test_manifeste_staging_donne_collecte_et_entrees_avec_effectifs(self):
        self.consolider()
        m = self.manifeste_staging()
        self.assertEqual(m["collecte"]["date_collecte_utc"], "2026-11-27T20:47:30Z")
        self.assertEqual(m["collecte"]["licence"], "Licence Ouverte (fr-lo)")
        entrees = {e["fichier"]: e for e in m["entrees"]}
        self.assertEqual(set(entrees), set(FICHIERS))
        self.assertEqual(entrees["occitanie_communes_2024.csv"]["lignes"], 15)
        self.assertEqual(entrees["ecarts_communes_2024_2025.csv"]["lignes"], 2)
        self.assertEqual(entrees["mouvements_communes_2024_2025.csv"]["sha256"],
                         hashlib.sha256(MOUVEMENTS.encode("utf-8")).hexdigest())

    def test_date_de_collecte_absente_ou_invalide_refusee(self):
        for valeur in (None, "hier", "2026-11-27"):
            def fixer(m, v=valeur):
                if v is None:
                    del m["date_collecte_utc"]
                else:
                    m["date_collecte_utc"] = v
            self.manifeste = self.preparer(modifier_manifeste=fixer)
            r = self.consolider()
            self.assertEqual(r["statut"], "ECHEC", valeur)
            self.assertTrue(any("date_collecte_utc" in m for m in r["motifs"]), (valeur, r["motifs"]))


class TestPromotion(Base):
    def test_fichier_non_controle_refuse(self):
        self.manifeste = self.preparer(conforme=False)
        self.assertRefus("occitanie_communes_2024.csv")

    def test_fichier_absent_de_la_couche_brute_refuse(self):
        self.manifeste = self.preparer(omettre=["mouvements_communes_2024_2025.csv"])
        self.assertRefus("mouvements_communes_2024_2025.csv")

    def test_empreinte_du_manifeste_differente_du_fichier_refuse(self):
        def fausser(m):
            m["sorties_sha256"]["occitanie_communes_2025.csv"] = "0" * 64
        self.manifeste = self.preparer(modifier_manifeste=fausser)
        self.assertRefus("occitanie_communes_2025.csv")

    def test_lot_incomplet_dans_le_manifeste_refuse(self):
        def retirer(m):
            del m["sorties_sha256"]["ecarts_communes_2024_2025.csv"]
        self.manifeste = self.preparer(modifier_manifeste=retirer)
        self.assertRefus("lot incomplet")

    def test_fichier_inconnu_dans_le_manifeste_refuse(self):
        def ajouter(m):
            m["sorties_sha256"]["autre.csv"] = "1" * 64
        self.manifeste = self.preparer(modifier_manifeste=ajouter)
        self.assertRefus("fichier inattendu")

    def test_manifeste_illisible_refuse(self):
        self.manifeste.write_text("{pas du json", encoding="utf-8")
        self.assertRefus("manifeste")

    def test_cle_repetee_dans_le_manifeste_refusee(self):
        self.manifeste.write_text('{"sorties_sha256": {}, "sorties_sha256": {}}', encoding="utf-8")
        self.assertRefus("manifeste")


class TestPortesDeQualite(Base):
    def essayer(self, nom, texte, fragment):
        self.manifeste = self.preparer(remplacements={nom: texte})
        r = self.assertRefus(fragment)
        self.assertEqual(self.rejets()["statut"], "ECHEC")
        return r

    def test_table_vide_refusee(self):
        self.essayer("occitanie_communes_2025.csv", "COM,DEP,REG,TYPECOM,LIBELLE,NCC\n", "aucune ligne")

    def test_en_tete_invalide_refuse(self):
        self.essayer("occitanie_communes_2025.csv",
                     COMMUNES_2025.replace("COM,DEP,REG,TYPECOM,LIBELLE,NCC", "COM,DEP,REG,LIBELLE,NCC"),
                     "en-tête")

    def test_ligne_mal_formee_refusee(self):
        self.essayer("occitanie_communes_2025.csv", COMMUNES_2025 + "09999,09\n", "ligne rejetée")

    def test_code_commune_invalide_refuse(self):
        self.essayer("occitanie_communes_2025.csv",
                     COMMUNES_2025 + "9999,09,76,COM,Court,COURT\n", "ligne rejetée")

    def test_code_commune_incoherent_avec_le_departement_refuse(self):
        self.essayer("occitanie_communes_2025.csv",
                     COMMUNES_2025 + "31999,09,76,COM,Ailleurs,AILLEURS\n", "ligne rejetée")

    def test_departement_hors_occitanie_refuse(self):
        self.essayer("occitanie_communes_2025.csv",
                     COMMUNES_2025 + "75001,75,76,COM,Paris,PARIS\n", "ligne rejetée")

    def test_region_differente_de_76_refusee(self):
        self.essayer("occitanie_communes_2025.csv",
                     COMMUNES_2025 + "09999,09,84,COM,Autre,AUTRE\n", "ligne rejetée")

    def test_type_commune_autre_que_com_refuse(self):
        self.essayer("occitanie_communes_2025.csv",
                     COMMUNES_2025 + "09999,09,76,COMD,Deleguee,DELEGUEE\n", "ligne rejetée")

    def test_libelle_vide_refuse(self):
        self.essayer("occitanie_communes_2025.csv",
                     COMMUNES_2025 + "09999,09,76,COM,,\n", "ligne rejetée")

    def test_commune_en_double_dans_un_millesime_refusee(self):
        self.essayer("occitanie_communes_2025.csv",
                     COMMUNES_2025 + "09001,09,76,COM,Aigues-Juntes,AIGUES JUNTES\n", "doublon")

    def test_departement_manquant_dans_un_millesime_refuse(self):
        sans_82 = "".join(l for l in COMMUNES_2025.splitlines(True) if not l.startswith("82"))
        self.essayer("occitanie_communes_2025.csv", sans_82, "couverture")

    def test_effectifs_differents_du_manifeste_refuses(self):
        self.manifeste = self.preparer(
            remplacements={"occitanie_communes_2025.csv":
                           COMMUNES_2025 + "09002,09,76,COM,Aigues-Vives,AIGUES VIVES\n"})
        self.assertRefus("effectif")

    def test_date_d_effet_invalide_refusee(self):
        self.essayer("mouvements_communes_2024_2025.csv",
                     MOUVEMENTS + "2025-13-45,32,COM,09001,A,COM,09001,B\n", "ligne rejetée")

    def test_mouvement_en_double_refuse(self):
        self.essayer("mouvements_communes_2024_2025.csv",
                     MOUVEMENTS + MOUVEMENTS.splitlines()[1] + "\n", "doublon")

    def test_mouvements_vides_refuses(self):
        self.essayer("mouvements_communes_2024_2025.csv", MOUVEMENTS.splitlines()[0] + "\n", "aucune ligne")

    def test_ecarts_non_conformes_au_recalcul_refuses(self):
        self.essayer("ecarts_communes_2024_2025.csv", ECARTS.splitlines()[0] + "\n"
                     + ECARTS.splitlines()[1] + "\n", "écarts")

    def test_rejets_detailles_dans_le_rapport(self):
        self.essayer("occitanie_communes_2025.csv",
                     COMMUNES_2025 + "9999,09,76,COM,Court,COURT\n", "ligne rejetée")
        rejet = self.rejets()["rejets"][0]
        self.assertEqual((rejet["fichier"], rejet["champ"], rejet["valeur"]),
                         ("occitanie_communes_2025.csv", "COM", "9999"))
        self.assertIn("ligne", rejet)


class TestPublicationGroupee(Base):
    def test_echec_sur_le_manifeste_conserve_le_dernier_lot_valide(self):
        self.consolider()
        avant = self.figer()
        self.manifeste = self.preparer(remplacements={
            "mouvements_communes_2024_2025.csv":
                MOUVEMENTS + "2025-01-01,33,COM,09001,Commune 09,COM,09001,Commune 09 bis\n"})
        vrai = os.replace
        deja = []

        def echouer(src, dst, *a, **k):
            if Path(dst).name == "cog.manifest.json" and not deja:
                deja.append(1)  # une seule panne : la restauration doit pouvoir aboutir
                raise OSError("disque plein simulé")
            return vrai(src, dst, *a, **k)
        with mock.patch("scripts.consolider_meteo.os.replace", side_effect=echouer):
            with self.assertRaises(OSError):
                self.consolider()
        self.assertEqual(self.figer(), avant)

    def test_arret_brutal_est_repare_au_lancement_suivant(self):
        self.consolider()
        valide = self.figer()
        (self.sortie / "commune_cog.csv.precedent").write_bytes(valide["commune_cog.csv"])
        (self.sortie / "commune_cog.csv").write_bytes(b"partiel")
        for nom in ("departement_cog.csv", "mouvement_commune.csv", "cog.manifest.json"):
            (self.sortie / (nom + ".precedent")).write_bytes(valide[nom])
        r = self.consolider()
        self.assertEqual(r["statut"], "INCHANGE")
        self.assertEqual(self.figer(), valide)

    def test_lot_refuse_ne_touche_pas_au_lot_valide(self):
        self.consolider()
        avant = {n: o for n, o in self.figer().items()}
        self.manifeste = self.preparer(remplacements={
            "occitanie_communes_2025.csv": COMMUNES_2025 + "9999,09,76,COM,Court,COURT\n"})
        r = self.consolider()
        self.assertEqual(r["statut"], "ECHEC")
        for nom, contenu in avant.items():
            self.assertEqual((self.sortie / nom).read_bytes(), contenu)

    def test_lot_valide_apres_refus_supprime_le_rapport(self):
        self.manifeste = self.preparer(remplacements={
            "occitanie_communes_2025.csv": COMMUNES_2025 + "9999,09,76,COM,Court,COURT\n"})
        self.assertEqual(self.consolider()["statut"], "ECHEC")
        self.manifeste = self.preparer()
        self.assertEqual(self.consolider()["statut"], "ECRIT")
        self.assertFalse((self.sortie / "_rejets" / "dernier_rejet.json").exists())

    def test_verrou_deja_pris_refuse_sans_rien_ecrire(self):
        with verrou_dossier(self.sortie):
            with self.assertRaises(VerrouPris):
                self.consolider()
        self.assertFalse((self.sortie / "commune_cog.csv").exists())


class TestLigneDeCommande(Base):
    def test_main_code_zero_puis_un(self):
        args = [str(self.manifeste), "--zone-brute", str(self.zone), "--source", SOURCE,
                "--sortie", str(self.sortie)]
        self.assertEqual(main(args), 0)
        self.manifeste = self.preparer(remplacements={
            "occitanie_communes_2025.csv": COMMUNES_2025 + "9999,09,76,COM,Court,COURT\n"})
        self.assertEqual(main(args), 1)

    def test_execution_directe_du_script(self):
        racine = Path(__file__).resolve().parents[1]
        r = subprocess.run([sys.executable, str(racine / "scripts" / "consolider_cog.py"),
                            str(self.manifeste), "--zone-brute", str(self.zone), "--source", SOURCE,
                            "--sortie", str(self.sortie)],
                           capture_output=True, text=True, encoding="utf-8", cwd=self.racine)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["statut"], "ECRIT")


if __name__ == "__main__":
    unittest.main()
