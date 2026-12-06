"""Oracles synthétiques indépendants du DDL et du chargeur de production."""
import csv
import json
import unittest
from collections import defaultdict
from datetime import date
from pathlib import Path


HERE = Path(__file__).resolve().parent
FIXTURE = HERE / 'fixtures/territoire_scd2/conques.json'
MOUVEMENTS = HERE.parent / 'datasets/public/insee_cog_2025/mouvements_communes_2024_2025.csv'


def version(sk, code, debut, fin=None, **attributes):
    return dict(sk=sk, code=code, debut=debut, fin=fin, courante=fin is None,
                source='fixture', millesime=2024, **attributes)


def violations(versions):
    errors = set()
    codes = defaultdict(list)
    if len({v['sk'] for v in versions}) != len(versions):
        errors.add('cle_technique_dupliquee')
    for v in versions:
        codes[v['code']].append(v)
        debut = date.fromisoformat(v['debut'])
        fin = date.fromisoformat(v['fin']) if v['fin'] is not None else None
        if fin is not None and fin <= debut:
            errors.add('intervalle_invalide')
        if v['courante'] != (fin is None):
            errors.add('indicateur_courant_incoherent')
        if not v['source'] or not v['millesime']:
            errors.add('provenance_absente')
    for group in codes.values():
        if sum(v['courante'] for v in group) > 1:
            errors.add('versions_courantes_multiples')
        ordered = sorted(group, key=lambda v: v['debut'])
        for previous, following in zip(ordered, ordered[1:]):
            if previous['fin'] is None or previous['fin'] > following['debut']:
                errors.add('chevauchement')
    return errors


def rattacher(versions, code_source, jour):
    matching = [v for v in versions if v['code'] == code_source
                and v['debut'] <= jour and (v['fin'] is None or jour < v['fin'])]
    if len(matching) != 1:
        return ('AMBIGU' if matching else 'HORS_COUVERTURE', None, code_source)
    return 'RATTACHE', matching[0]['sk'], code_source


def rejeu(existant, lot):
    """Oracle de rejeu à identité stable, avec détection de conflit de contenu."""
    index = {(v['code'], v['debut']): v for v in existant}
    for v in lot:
        key = (v['code'], v['debut'])
        if key in index and index[key] != v:
            raise ValueError('Contenu différent pour une version déjà chargée')
        index[key] = v
    return list(index.values())


class TestQualificationSCD2Territoire(unittest.TestCase):
    def test_version_valide_et_provenance(self):
        current = version(1, '09001', '2024-01-01')
        self.assertEqual(violations([current]), set())
        self.assertEqual(violations([dict(current, source='')]), {'provenance_absente'})
        self.assertEqual(violations([dict(current, courante=False)]), {'indicateur_courant_incoherent'})

    def test_versions_successives_et_libelle(self):
        versions = [version(1, '09001', '2024-01-01', '2025-01-01', libelle='Ancien'),
                    version(2, '09001', '2025-01-01', libelle='Nouveau')]
        self.assertEqual(violations(versions), set())
        self.assertEqual(rattacher(versions, '09001', '2024-12-31')[1], 1)
        self.assertEqual(rattacher(versions, '09001', '2025-01-01')[1], 2)

    def test_chevauchement_et_plusieurs_versions_courantes(self):
        versions = [version(1, '09001', '2024-01-01'), version(2, '09001', '2025-01-01')]
        self.assertEqual(violations(versions), {'chevauchement', 'versions_courantes_multiples'})
        self.assertEqual(rattacher(versions, '09001', '2025-01-02'), ('AMBIGU', None, '09001'))

    def test_trou_temporel(self):
        versions = [version(1, '09001', '2024-01-01', '2024-08-01'),
                    version(2, '09001', '2025-01-01')]
        self.assertEqual(violations(versions), set())
        self.assertEqual(rattacher(versions, '09001', '2024-12-01'), ('HORS_COUVERTURE', None, '09001'))

    def test_fusion_et_commune_disparue(self):
        versions = [version(1, '09088', '2024-01-01', '2025-01-01', perimetre='Caychax'),
                    version(2, '09287', '2024-01-01', '2025-01-01', perimetre='Senconac'),
                    version(3, '09088', '2025-01-01', perimetre='Caychax et Senconac')]
        self.assertEqual(violations(versions), set())
        self.assertEqual(rattacher(versions, '09287', '2024-12-31')[1], 2)
        self.assertEqual(rattacher(versions, '09287', '2025-01-01'), ('HORS_COUVERTURE', None, '09287'))
        self.assertEqual(rattacher(versions, '09088', '2025-01-01')[1], 3)

    def test_conques_avant_a_et_apres_effet(self):
        fixture = json.loads(FIXTURE.read_bytes())
        movement = fixture['mouvement_cog_observe']
        with MOUVEMENTS.open(encoding='utf-8-sig', newline='') as stream:
            actual = next(r for r in csv.DictReader(stream) if r['MOD'] == '50')
        self.assertEqual((actual['DATE_EFF'], actual['COM_AV'], actual['COM_AP'], actual['LIBELLE_AP']),
                         tuple(movement[k] for k in ('date_effet', 'code_avant', 'code_apres', 'libelle')))
        versions = fixture['versions']
        self.assertEqual(violations(versions), set())
        for code, day, expected in [('12076', '2024-03-03', 1), ('12076', '2024-03-04', None),
                                    ('12218', '2024-03-03', None), ('12218', '2024-03-04', 2),
                                    ('12218', '2024-03-05', 2)]:
            with self.subTest(code=code, day=day):
                status = 'RATTACHE' if expected else 'HORS_COUVERTURE'
                self.assertEqual(rattacher(versions, code, day), (status, expected, code))

    def test_retouche_historique_mettant_un_fait_en_defaut(self):
        initial = [version(1, '09001', '2024-01-01', '2025-01-01')]
        correction = [dict(initial[0], fin='2024-06-01')]
        fact = ('09001', '2024-10-01')
        self.assertEqual(rattacher(initial, *fact)[1], 1)
        self.assertEqual(rattacher(correction, *fact)[0], 'HORS_COUVERTURE')

    def test_rejeu_idempotent_et_conflit(self):
        lot = [version(1, '09001', '2024-01-01')]
        self.assertEqual(rejeu(rejeu([], lot), lot), lot)
        with self.assertRaisesRegex(ValueError, 'Contenu différent'):
            rejeu(lot, [dict(lot[0], millesime=2025)])
