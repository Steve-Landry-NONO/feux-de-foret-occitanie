"""Critères de sortie du chargement complet (ETL-FINAL-02) : contrôle pur, sans base ni données."""
import copy
import unittest

from scripts.recette import chargement_complet as recette

CONFORME = {
    "premier_passage": {"cog": "APPLIQUE", "mdf": ["CHARGE", "CHARGE", "CHARGE"]},
    "rejeu": {"cog": "DEJA_APPLIQUE", "mdf": ["DEJA_CHARGE", "DEJA_CHARGE", "DEJA_CHARGE"]},
    "comptes": {"previsions": 9646, "communes_2024": 4453, "communes_2025": 4446, "mouvements": 26,
                "attestations": 2, "lots_cog": ["APPLIED"],
                "journaux": {"RECONCILED": 8}, "references_mdf": 3},
    "rejeu_sans_ecriture": True,
}


class TestCriteresDeSortie(unittest.TestCase):
    def test_resultat_conforme(self):
        self.assertEqual(recette.ecarts_aux_criteres(CONFORME), [])

    def test_chaque_critere_manque_est_nomme(self):
        for cle, valeur in (("previsions", 9645), ("communes_2024", 0), ("communes_2025", 4447),
                            ("mouvements", 25), ("attestations", 1), ("lots_cog", ["CONFORME"]),
                            ("journaux", {"RECONCILED": 7, "FAILED": 1}), ("references_mdf", 2)):
            observe = copy.deepcopy(CONFORME)
            observe["comptes"][cle] = valeur
            ecarts = recette.ecarts_aux_criteres(observe)
            self.assertEqual(len(ecarts), 1, (cle, ecarts))
            self.assertIn(cle, ecarts[0])

    def test_rejeu_qui_ecrit_ou_qui_recharge_est_signale(self):
        observe = copy.deepcopy(CONFORME)
        observe["rejeu_sans_ecriture"] = False
        observe["rejeu"]["mdf"][0] = "CHARGE"
        self.assertEqual(len(recette.ecarts_aux_criteres(observe)), 2)

    def test_premier_passage_en_echec_signale(self):
        observe = copy.deepcopy(CONFORME)
        observe["premier_passage"]["cog"] = "ECHEC"
        self.assertEqual(len(recette.ecarts_aux_criteres(observe)), 1)


if __name__ == "__main__":
    unittest.main()
