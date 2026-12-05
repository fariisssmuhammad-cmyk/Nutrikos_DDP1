"""Batas indikator kalender; perhitungan core tetap dipakai apa adanya."""
import unittest
from nutrikos.sanctuary import day_status


class TestCalendar(unittest.TestCase):
    def entries(self, calories=1000, fiber=30, tags=None, count=4):
        components = ["Makanan Pokok", "Lauk Pauk", "Sayur-mayur", "Buah-buahan", "Susu"]
        return [{"id_makanan": "TEST", "id_entri": "test-entry", "nama_makanan": "Menu uji", "kategori": "Manual",
                 "kalori_kkal": calories, "protein_gram": 0, "karbo_gram": 0,
                 "lemak_gram": 0, "serat_gram": fiber, "porsi": 1,
                 "komponen_4s5s": components[:count], "tag_pola": tags or []}]

    def test_status_thresholds_and_priority(self):
        target = {"target_kalori": 1000}
        self.assertEqual(day_status([], target, []), "kosong")
        for amount, expected in ((699, "kurang"), (700, "seimbang"), (799, "seimbang"),
                                 (800, "sehat"), (1150, "sehat"), (1151, "kurang")):
            self.assertEqual(day_status(self.entries(amount), target, []), expected)
        self.assertEqual(day_status(self.entries(count=2), target, []), "kurang")
        self.assertEqual(day_status(self.entries(fiber=1), target, []), "seimbang")
        self.assertEqual(day_status(self.entries(tags=["minuman_manis"]), target, []), "seimbang")
        self.assertEqual(day_status(self.entries(1200, tags=["minuman_manis"]), target, []), "kurang")


if __name__ == "__main__":
    unittest.main()
