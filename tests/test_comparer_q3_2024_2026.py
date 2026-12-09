"""Tests du comparateur Q3 2024–2026 sur un jeu synthétique isolé."""
import csv
import tempfile
import unittest
from pathlib import Path

from scripts.recette.comparer_q3_2024_2026 import (
    ANNEE_EXTENSION,
    ANNEES_HISTORIQUES,
    HORIZONS,
    SEUILS,
    TERRITOIRES,
    verifier,
)


class ComparateurQ3Test(unittest.TestCase):
    def _fixtures(self, directory):
        history = Path(directory) / "historique.csv"
        sql = Path(directory) / "observations.txt"
        with history.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["annee", "territoire", "horizon", "seuil", "jours_eligibles", "jours_surveillance"])
            for year in sorted(ANNEES_HISTORIQUES):
                for territory in sorted(TERRITOIRES):
                    for horizon in sorted(HORIZONS):
                        for threshold in sorted(SEUILS):
                            eligible = 100
                            surveillance = int(threshold) * 10 + (1 if horizon == "J+1" else 2)
                            writer.writerow([year, territory, horizon, threshold, eligible, surveillance])

        with sql.open("w", encoding="utf-8") as stream:
            for year in sorted(ANNEES_HISTORIQUES | {ANNEE_EXTENSION}):
                for territory in sorted(TERRITOIRES):
                    for horizon in sorted(HORIZONS):
                        for threshold in sorted(SEUILS):
                            eligible = 100
                            surveillance = int(threshold) * 10 + (1 if horizon == "J+1" else 2)
                            stream.write(
                                f"{year}|{territory}|{horizon}|{threshold}|{eligible}|{surveillance}\n"
                            )
        return sql, history

    def test_168_historiques_et_84_2026(self):
        with tempfile.TemporaryDirectory() as directory:
            sql, history = self._fixtures(directory)
            result = verifier(sql, history)
        self.assertEqual(result["historical_keys_matched"], 168)
        self.assertEqual(result["extension_2026_keys_present"], 84)
        self.assertEqual(result["total_sql_keys"], 252)
        self.assertFalse(result["bdiff_coverage_checked_by_comparator"])

    def test_refuse_sortie_sql_mixte(self):
        with tempfile.TemporaryDirectory() as directory:
            sql, history = self._fixtures(directory)
            lines = sql.read_text(encoding="utf-8").splitlines()
            lines[0] += "|synthetique"
            sql.write_text("\n".join(lines) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "six champs météo"):
                verifier(sql, history)

    def test_refuse_un_schema_oracle_avec_colonnes_bdiff(self):
        with tempfile.TemporaryDirectory() as directory:
            sql, history = self._fixtures(directory)
            lines = history.read_text(encoding="utf-8").splitlines()
            lines[0] += ",jours_feu_couverts"
            history.write_text("\n".join(lines) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Schéma oracle interdit"):
                verifier(sql, history)

    def test_refuse_une_combinaison_2026_manquante(self):
        with tempfile.TemporaryDirectory() as directory:
            sql, history = self._fixtures(directory)
            lines = sql.read_text(encoding="utf-8").splitlines()
            sql.write_text("\n".join(lines[:-1]) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "252 clés"):
                verifier(sql, history)


if __name__ == "__main__":
    unittest.main()
