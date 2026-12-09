import csv
import hashlib
import io
import json
import tempfile
import unittest
from collections import Counter
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, urlparse

from shapely import STRtree, box
from shapely.geometry import LineString, Polygon, mapping

from scripts import calculer_exposition_forestiere_31 as calcul
from scripts import extraire_ign_foret_31 as collecte


class TestPilote(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def pages(self, ids, delta=0, crs="EPSG::2154", dep="31"):
        def response(url, timeout):
            query = parse_qs(urlparse(url).query)
            offset = int(query["STARTINDEX"][0])
            count = int(query["COUNT"][0])
            features = [{"properties": {"id": i, "dep": dep}} for i in ids[offset:offset+count]]
            data = dict(numberMatched=len(ids), numberReturned=count+delta, features=features,
                        crs={"properties": {"name": crs}})
            return io.BytesIO(json.dumps(data).encode())
        with patch.object(collecte.urllib.request, "urlopen", side_effect=response):
            return collecte.extract("couche", "id", "dep", len(ids), "foret", self.root, size=2)

    def test_derniere_page_partielle(self):
        pages = self.pages([1, 2, 3])
        self.assertEqual([(p["file"], p["count"]) for p in pages],
                         [("foret-00000.json", 2), ("foret-00002.json", 1)])

    def test_rejet_pages_incoherentes(self):
        for args in [([1, 2, 2],), ([2, 3, 1],), ([1], -1), ([1], 0, "EPSG::4326"),
                     ([1], 0, "EPSG::2154", "32")]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                self.pages(*args)

    def test_geometrie_invalide_et_degenerescence(self):
        stats = Counter()
        bow = Polygon([(0, 0), (2, 2), (0, 2), (2, 0), (0, 0)])
        repaired = calcul.validated_geometry({"geometry": mapping(bow)}, stats, "foret")
        self.assertTrue(repaired.is_valid)
        self.assertEqual(repaired.area, 2)
        self.assertEqual(stats["foret_invalides_reparees"], 1)
        with self.assertRaisesRegex(ValueError, "sans surface"):
            calcul.validated_geometry({"id": "test", "geometry": mapping(LineString([(0, 0), (1, 1)]))},
                                      stats, "foret")

    def test_decoupage_union_et_absence(self):
        index = STRtree([box(0, 0, 2, 2), box(1, 0, 4, 2)])
        self.assertEqual(calcul.clipped_areas(index, box(0, 0, 3, 2)), (6, 8))
        self.assertEqual(calcul.clipped_areas(index, box(5, 5, 6, 6)), (0, 0))

    def test_publication_restaure_ancien_lot(self):
        out = self.root / "lot"
        old = {"sortie_sha256": hashlib.sha256(b"ancien").hexdigest()}
        new = {"sortie_sha256": hashlib.sha256(b"nouveau").hexdigest()}
        calcul.publish(out, b"ancien", old)
        with self.assertRaises(ValueError):
            calcul.publish(out, b"incorrect", new)
        rename = Path.rename

        def interrompre(source, target):
            if source.name == "lot" and source.parent != self.root:
                raise OSError("interruption de promotion")
            return rename(source, target)

        with patch.object(Path, "rename", interrompre), self.assertRaises(OSError):
            calcul.publish(out, b"nouveau", new)
        self.assertEqual((out / calcul.TABLE).read_bytes(), b"ancien")
        self.assertEqual(json.loads((out / "manifest.json").read_bytes()), old)
        calcul.publish(out, b"nouveau", new)
        self.assertEqual(calcul.sha(out / calcul.TABLE), new["sortie_sha256"])

    def test_lot_versionne(self):
        lot = Path(__file__).resolve().parents[1] / "datasets/public/exposition_forestiere_31"
        table = lot / calcul.TABLE
        self.assertEqual(calcul.sha(table), json.loads((lot / "manifest.json").read_bytes())["sortie_sha256"])
        with table.open(encoding="utf-8", newline="") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows), 586)
        self.assertEqual(len({r["code_insee"] for r in rows}), 586)
        self.assertEqual(sum(Decimal(r["surface_masque_foret_m2"]) for r in rows),
                         Decimal("1504795828.24"))
