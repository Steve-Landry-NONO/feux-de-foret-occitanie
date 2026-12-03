import csv
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from scripts import qualifier_cog_occitanie as cog


ROOT = Path(__file__).resolve().parents[1]
LOT = ROOT / 'datasets/public/insee_cog_2025'


class TestQualificationCog(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.lot = Path(workspace.name) / 'lot'
        shutil.copytree(LOT, self.lot)
        self.manifest = self.lot / 'manifest.json'

    def modifier_csv(self, name, mutation):
        path = self.lot / name
        rows = list(csv.reader(path.read_text(encoding='utf-8-sig').splitlines()))
        mutation(rows)
        with path.open('w', encoding='utf-8', newline='') as stream:
            csv.writer(stream).writerows(rows)
        m = json.loads(self.manifest.read_bytes())
        m['sorties_sha256'][name] = cog.sha256(path.read_bytes())
        self.manifest.write_text(json.dumps(m), encoding='utf-8')

    def assertEchec(self, message):
        result = cog.qualifier(self.lot)
        self.assertEqual(result['code_sortie'], 1)
        self.assertIn(message, result['erreurs'][0])

    def test_lot_versionne_et_cli_incomplet(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / 'scripts/qualifier_cog_occitanie.py'), str(self.lot)],
            capture_output=True, check=False,
        )
        self.assertEqual(result.returncode, 2, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report['erreurs'], [])
        self.assertEqual([report['effectifs'][str(y)]['total'] for y in (2024, 2025)], [4453, 4446])
        self.assertEqual(report['comparaison']['communs'], 4445)
        self.assertEqual(report['mouvements']['relations'], 26)

    def test_original_fourni_non_conforme(self):
        (self.lot / 'v_commune_2024.csv').write_bytes(b'invalide')
        result = cog.qualifier(self.lot, originaux=self.lot)
        self.assertEqual(result['code_sortie'], 1)
        self.assertEqual(result['originaux']['v_commune_2024.csv']['statut'], 'ECHEC')

    def test_fichier_manquant(self):
        (self.lot / cog.DEPARTEMENTS).unlink()
        self.assertEchec(cog.DEPARTEMENTS)

    def test_empreinte_incorrecte(self):
        (self.lot / cog.DEPARTEMENTS).write_bytes(b'invalide')
        self.assertEchec('Empreinte incorrecte')

    def test_manifeste_malforme_et_cle_dupliquee(self):
        for raw, message in [(b'{', 'Expecting'), (b'{"x":1,"x":2}', 'dupliquée')]:
            with self.subTest(raw=raw):
                self.manifest.write_bytes(raw)
                self.assertEchec(message)

    def test_manifeste_entrees_manquantes_dupliquees_et_invalides(self):
        original = self.manifest.read_bytes()
        for mutation, message in [
            (lambda m: m['archives'].pop(), 'Périmètre archives'),
            (lambda m: m['sources'].append(m['sources'][0]), 'dupliquée'),
            (lambda m: m['archives'][0].update(sha256='invalide'), 'SHA-256'),
        ]:
            with self.subTest(message=message):
                manifest = json.loads(original)
                mutation(manifest)
                self.manifest.write_text(json.dumps(manifest), encoding='utf-8')
                self.assertEchec(message)

    def test_cle_commune_dupliquee(self):
        self.modifier_csv(cog.COMMUNES[2024], lambda rows: rows.append(rows[1]))
        self.assertEchec('clé dupliquée')

    def test_zero_initial_perdu(self):
        self.modifier_csv(cog.COMMUNES[2024], lambda rows: rows[1].__setitem__(0, '9001'))
        self.assertEchec('code ou département incohérent')

    def test_departement_incoherent(self):
        self.modifier_csv(cog.COMMUNES[2024], lambda rows: rows[1].__setitem__(1, '31'))
        self.assertEchec('code ou département incohérent')

    def test_valeur_obligatoire_manquante(self):
        self.modifier_csv(cog.COMMUNES[2024], lambda rows: rows[1].__setitem__(4, ''))
        self.assertEchec('valeur obligatoire manquante')

    def test_date_mouvement_invalide(self):
        self.modifier_csv(cog.MOUVEMENTS, lambda rows: rows[1].__setitem__(0, '2024-02-30'))
        self.assertEchec('day is out of range')

    def test_mouvement_duplique(self):
        self.modifier_csv(cog.MOUVEMENTS, lambda rows: rows.append(rows[1]))
        self.assertEchec('Mouvement dupliqué')

    def test_jointure_ambigue_absente_et_conflit(self):
        events = [{'Code INSEE': c, 'Département': '09'} for c in ('09001', '09002', '09003', '09004')]
        communes = [{'COM': c, 'DEP': d} for c, d in
                    [('09001', '09'), ('09001', '09'), ('09003', '31'), ('09004', '09')]]
        report = cog.raccorder_annuel(events, communes)
        self.assertEqual(report['apres_diagnostic'], 4)
        self.assertEqual(report['apres_jointure_externe_brute'], 5)
        self.assertEqual([report[key] for key in ('ambigu', 'absent', 'conflit_departement', 'correspondance')],
                         [1, 1, 1, 1])
        self.assertEqual(events[1]['Code INSEE'], '09002')

    def test_disparition_et_changement_de_code(self):
        report = cog.qualifier(self.lot)
        conques = next(row for row in report['mouvements']['detail'] if row['MOD'] == '50')
        self.assertEqual((conques['DATE_EFF'], conques['COM_AV'], conques['COM_AP']),
                         ('2024-03-04', '12076', '12218'))
        diff = {row['COM']: row['statut'] for row in report['comparaison']['detail']}
        self.assertEqual((diff['12076'], diff['12218']), ('disparu', 'apparu'))

    def test_absence_au_raccord_annuel_bloquante(self):
        manifest = self.lot / 'manifest.json'
        bdiff = self.lot / 'bdiff'
        bdiff.mkdir()
        (bdiff / manifest.name).write_text('{"extractions":[]}', encoding='utf-8')
        ok = {'Code INSEE': '09001', 'Département': '09'}
        missing = {'Code INSEE': '09999', 'Département': '09'}
        for year in (2024, 2025):
            with self.subTest(year=year), patch.object(
                cog, 'lire_evenements',
                side_effect=lambda _, y, __: ([missing if y == year else ok], 'a' * 64),
            ):
                report = cog.qualifier(self.lot, bdiff=bdiff)
                self.assertEqual(report['code_sortie'], 1)
                self.assertIn(f'Absence au raccord annuel attendu : {year}_cog_{year}', report['erreurs'])
