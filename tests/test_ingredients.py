import json
import unittest
from xml.etree import ElementTree
from zipfile import ZipFile

from nutrikos.balance import komponen_entri
from nutrikos.core import total_asupan, ubah_porsi
from nutrikos.ingredients import DATASET, build_meal, load_ingredients


class TestIngredients(unittest.TestCase):
    def test_dataset_matches_source_and_groups(self):
        records = json.loads(DATASET.read_text(encoding="utf-8"))
        with ZipFile(DATASET.parents[1] / "template_gizi_bahan_lengkap.xlsx") as source:
            rows = ElementTree.fromstring(source.read("xl/worksheets/sheet1.xml")).findall(".//{*}row")
        headers = [cell.findtext(".//{*}t") for cell in rows[0]]
        self.assertEqual(len(records), 250)
        self.assertEqual(len(load_ingredients()), 250)
        self.assertEqual(len(rows), 251)
        groups = {"Makanan pokok": "Makanan Pokok", "Lauk hewani": "Lauk-Pauk",
                  "Lauk nabati": "Lauk-Pauk", "Susu": "Lauk-Pauk", "Sayuran": "Sayuran",
                  "Buah-buahan": "Buah-buahan", "Minuman": None, "Bumbu dan pelengkap": None}
        for record, row in zip(records, rows[1:]):
            for field, cell in zip(headers, row):
                numeric = cell.findtext("{*}v")
                expected = float(numeric) if numeric is not None else cell.findtext(".//{*}t")
                self.assertEqual(record[field], expected)
            self.assertEqual(record["komponen_isi_piringku"], groups[record["kategori"]])

    def test_weighted_totals_and_portion_edit(self):
        entry = build_meal("Nasi dan tempe", load_ingredients(), {"BHN-001": 150, "BHN-003": 25})
        expected = {"kalori_kkal": 320.25, "protein_gram": 9.7, "lemak_gram": 2.65,
                    "karbo_gram": 63.075, "serat_gram": 0.3 + load_ingredients()["BHN-003"]["serat_g"] / 4}
        for key, value in expected.items():
            self.assertAlmostEqual(total_asupan([entry])[key], value)
            self.assertAlmostEqual(ubah_porsi(entry, 2)[key], 2 * value)
        self.assertEqual(komponen_entri(entry), ["Makanan Pokok", "Lauk-Pauk"])
        self.assertEqual([row["nama"] for row in entry["bahan_per_porsi"]], ["Nasi putih", "Tempe"])

    def test_legacy_and_explicit_empty_components(self):
        old = {"komponen_4s5s": ["Lauk Pauk", "Susu", "Sayur-mayur"]}
        self.assertEqual(komponen_entri(old), ["Lauk-Pauk", "Sayuran"])
        self.assertEqual(komponen_entri({**old, "komponen_isi_piringku": []}), [])
