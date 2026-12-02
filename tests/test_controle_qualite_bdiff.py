import csv
import hashlib
import io
import json
import struct
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from scripts.controler_qualite_bdiff import controler, TOTAL


class TestBDIFF(unittest.TestCase):
    def run_case(self, rows, manifest=True, bad_hash=False, annex=True, cli=False):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/'bdiff_2024.zip'
            s = io.StringIO()
            w = csv.writer(s, delimiter=';')
            w.writerow([f'Nombre : {len(rows)}'])
            w.writerow(['Critères de sélection =>','Date de première alerte, de : 2024-01-01 00:00:00',"Date de première alerte, jusqu'à : 2024-12-31 23:59:00",'Région administrative : OCCITANIE','Type de feu : F'])
            w.writerow(['Année','Numéro','Département','Code INSEE','Date de première alerte',TOTAL,'Surface forêt (m2)'])
            w.writerows(rows)
            with zipfile.ZipFile(p,'w') as z:
                z.writestr('Incendies.csv',s.getvalue())
                z.writestr('Définitions.pdf',b'%PDF-1.4')
                if annex: z.writestr('Mention légales.pdf',b'%PDF-1.4')
            entry = None if not manifest else {'sha256': 'bad' if bad_hash else hashlib.sha256(p.read_bytes()).hexdigest()}
            if cli:
                cmd = [sys.executable, 'scripts/controler_qualite_bdiff.py', str(p), '--commit-source', 'synthetique']
                if manifest:
                    m = Path(tmp)/'manifest.json'
                    m.write_text(json.dumps({'extractions':[dict(entry, fichier=p.name)]}))
                    cmd += ['--manifest', str(m)]
                result = subprocess.run(cmd, capture_output=True, text=True)
                return result.returncode, json.loads(result.stdout)['resultats'][0]['statut']
            return controler(p,entry,2024)

    def row(self): return ['2024','1','09','09001','2024-01-01 12:00:00','10','']
    def test_conforme(self):
        r=self.run_case([self.row()]); self.assertEqual(r['statut'],'CONFORME_SUR_REGLES_BLOQUANTES'); self.assertEqual(r['surfaces']['Surface forêt (m2)']['vides'],1)
    def test_integrite(self):
        self.assertEqual(self.run_case([self.row()],False)['statut'],'NON_CONTROLE')
        self.assertEqual(self.run_case([self.row()],bad_hash=True)['statut'],'ECHEC')
    def test_doublon(self): self.assertEqual(self.run_case([self.row(),self.row()])['erreurs']['BDF-01_doublons'],1)
    def test_vide(self): self.assertEqual(self.run_case([])['statut'],'ECHEC')
    def test_annexe(self): self.assertEqual(self.run_case([self.row()],annex=False)['statut'],'ECHEC')
    def test_valeurs_invalides(self):
        for i,v in [(0,'2025'),(1,''),(2,'75'),(3,'31001'),(4,'2024-02-30 12:00:00'),(4,'2025-01-01 12:00:00'),(5,''),(5,'-1'),(5,'NaN'),(5,'abc')]:
            with self.subTest(i=i,v=v):
                row=self.row(); row[i]=v; self.assertEqual(self.run_case([row])['statut'],'ECHEC')
    def test_cli(self):
        for manifest, bad, expected in [(True,False,(0,'CONFORME_SUR_REGLES_BLOQUANTES')),(True,True,(1,'ECHEC')),(False,False,(2,'NON_CONTROLE'))]:
            with self.subTest(manifest=manifest,bad=bad):
                self.assertEqual(self.run_case([self.row()],manifest,bad,cli=True),expected)

    def test_flux_zip_corrompu_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / 'bdiff_2024.zip'
            with zipfile.ZipFile(p, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
                for name in ['Incendies.csv', 'Définitions.pdf', 'Mention légales.pdf']:
                    archive.writestr(name, 'contenu')
            raw = bytearray(p.read_bytes())
            nom, champ = struct.unpack_from('<HH', raw, 26)
            raw[30 + nom + champ] = 0xff  # Type de bloc DEFLATE réservé.
            p.write_bytes(raw)
            result = subprocess.run(
                [sys.executable, 'scripts/controler_qualite_bdiff.py', str(p),
                 '--commit-source', 'synthetique'],
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 1)
            self.assertEqual(result.stderr, '')
            rapport = json.loads(result.stdout)
            self.assertEqual(rapport['code_sortie'], 1)
            self.assertEqual(rapport['resultats'][0]['erreurs'], {'BDF-06_lecture': 1})

    def test_somme_inconnue_et_zero(self):
        col = 'Surface forêt (m2)'
        r = self.run_case([self.row()])
        self.assertIsNone(r['surfaces'][col]['somme'])
        self.assertEqual(r['surfaces'][col]['valides'], 0)
        row = self.row(); row[6] = '0'
        r = self.run_case([row])
        self.assertEqual(r['surfaces'][col]['somme'], '0')
        self.assertEqual(r['surfaces'][col]['valides'], 1)
        self.assertEqual(r['surfaces'][col]['zeros'], 1)

    def test_composante_superieure_avertissement(self):
        row = self.row(); row[6] = '11'
        r = self.run_case([row])
        self.assertEqual(r['statut'], 'CONFORME_SUR_REGLES_BLOQUANTES')
        self.assertEqual(r['avertissements']['composantes_superieures_total']['Surface forêt (m2)'], 1)

    def test_decimal_degrade_json(self):
        row = self.row(); row[6] = '1e999999999'
        r = self.run_case([row])
        self.assertEqual(r['erreurs']['BDF-06_lecture'], 1)
        self.assertTrue(all(surface['somme'] is None for surface in r['surfaces'].values()))
        self.assertEqual(self.run_case([row], cli=True), (1, 'ECHEC'))

    def test_manifestes_invalides_et_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/'bdiff_2024.zip'
            m = Path(tmp)/'manifest.json'
            e = {'fichier': p.name, 'sha256': 'a'*64}
            cmd = [sys.executable, 'scripts/controler_qualite_bdiff.py']
            base = [str(p), '--commit-source', 'synthetique']
            for raw in ['{', '[]', '{}', '{"extractions":[]}', json.dumps({'extractions':[{}]}),
                        json.dumps({'extractions':[e,e]}), json.dumps({'extractions':[dict(e,sha256='x')]}),
                        json.dumps({'extractions':[e, dict(e, fichier='bdiff_occitanie_2024.zip', sha256='b'*64)]}),
                        json.dumps({'extractions':[e, dict(e, fichier='bdiff_2025.zip')]}),
                        json.dumps({'extractions':[dict(e, annee=2025)]}),
                        json.dumps({'extractions':[e], 'invalide':float('nan')}),
                        '{"extractions":' + '['*2000 + '0' + ']'*2000 + '}',
                        json.dumps({'extractions':[e], 'sorties_sha256':{}}),
                        '{"extractions":[],"extractions":[]}']:
                with self.subTest(raw=raw):
                    m.write_text(raw, encoding='utf-8')
                    result = subprocess.run(cmd+base+['--manifest',str(m)], capture_output=True,text=True)
                    self.assertEqual(result.returncode,1)
                    self.assertEqual(json.loads(result.stdout)['code_sortie'],1)
            for args in [[], [str(p)], [str(p.with_name('bad.zip')), '--commit-source','x'],
                         base+[str(p)], base+[str(p.with_name('bdiff_occitanie_2024.zip'))],
                         [str(p.with_name('bdiff_0000.zip')), '--commit-source', 'x'],
                         base+['--manifest',str(m.with_name('absent.json'))], base]:
                with self.subTest(args=args):
                    result = subprocess.run(cmd+args,capture_output=True,text=True)
                    self.assertEqual(result.returncode,1)
                    rapport = json.loads(result.stdout)
                    self.assertEqual(rapport['code_sortie'],1)
                    self.assertEqual(bool(rapport['erreurs_globales']), args != base)
