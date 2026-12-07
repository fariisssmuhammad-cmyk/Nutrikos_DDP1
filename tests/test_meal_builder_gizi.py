"""Pengujian perhitungan gizi Meal Builder (tanpa Streamlit)."""

import json
import unittest
from pathlib import Path

from nutrikos.meal_builder_gizi import (KUNCI_GIZI, baca_jumlah, catatan_kehati_hatian, gizi_dari_gram,
                                        gram_dari_takaran, hitung_gizi_catatan, pecah_takaran, teks_ringkas)

NASI = {"id": "B1", "nama": "Nasi putih", "gram_per_satuan": {"centong": 100},
        "gizi_per_100g": {"kalori_kkal": 180, "protein_gram": 3.0, "karbo_gram": 39.8,
                          "lemak_gram": 0.3, "serat_gram": 0.2}}
TEH = {"id": "B2", "nama": "Teh manis", "status_gizi": "estimasi_umum_belum_terverifikasi",
       "gizi_per_100g": {"kalori_kkal": 30, "protein_gram": 0, "karbo_gram": 7.5,
                         "lemak_gram": 0, "serat_gram": 0}}
KOSONG = {"id": "B3", "nama": "Bahan tanpa data"}
PETA = {b["id"]: b for b in (NASI, TEH, KOSONG)}


class UjiTakaran(unittest.TestCase):
    def test_baca_jumlah(self) -> None:
        self.assertEqual(baca_jumlah("150"), 150.0)
        self.assertEqual(baca_jumlah("1,5"), 1.5)
        self.assertEqual(baca_jumlah("1/2"), 0.5)
        for buruk in ("", "abc", "0", "-3", "1/0", "1e9"):
            self.assertIsNone(baca_jumlah(buruk), buruk)

    def test_pecah_takaran(self) -> None:
        self.assertEqual(pecah_takaran("2 sendok makan"), (2.0, "sendok makan"))
        self.assertEqual(pecah_takaran("150 Gram"), (150.0, "gram"))
        self.assertIsNone(pecah_takaran(None))
        self.assertIsNone(pecah_takaran("sedikit"))

    def test_gram(self) -> None:
        self.assertEqual(gram_dari_takaran("150 gram"), (150.0, False))
        self.assertEqual(gram_dari_takaran("2 centong", NASI), (200.0, False))  # data khusus bahan
        self.assertEqual(gram_dari_takaran("1 gelas"), (240.0, True))            # perkiraan umum
        self.assertEqual(gram_dari_takaran("1 potong"), (None, False))           # bergantung bahan


class UjiGizi(unittest.TestCase):
    def test_gizi_dari_gram(self) -> None:
        g = gizi_dari_gram(NASI, 150)
        assert g is not None
        self.assertAlmostEqual(g["kalori_kkal"], 270.0)   # 180 x 1,5
        self.assertAlmostEqual(g["karbo_gram"], 59.7)
        self.assertIsNone(gizi_dari_gram(KOSONG, 100))
        self.assertIsNone(gizi_dari_gram(NASI, 0))

    def test_catatan_lengkap(self) -> None:
        h = hitung_gizi_catatan([{"id": "B1", "nama": "Nasi", "takaran": "150 gram"},
                                 {"id": "B2", "nama": "Teh", "takaran": "1 gelas"}], PETA)
        self.assertTrue(h["lengkap"])
        self.assertAlmostEqual(h["total"]["kalori_kkal"], 270 + 72)  # 30 x 2,4 = 72
        self.assertTrue(h["ada_perkiraan_satuan"])
        self.assertTrue(h["ada_estimasi_data"])
        self.assertEqual(len(catatan_kehati_hatian(h)), 3)

    def test_catatan_tidak_lengkap_tetap_jujur(self) -> None:
        h = hitung_gizi_catatan([{"id": "B1", "nama": "Nasi", "takaran": "1 centong"},
                                 {"id": "B2", "nama": "Teh", "takaran": None},
                                 {"id": "B3", "nama": "X", "takaran": "50 gram"},
                                 {"id": "B2", "nama": "Teh", "takaran": "1 potong"}], PETA)
        self.assertFalse(h["lengkap"])
        self.assertEqual(h["dihitung"], 1)
        self.assertEqual([d["status"] for d in h["detail"]],
                         ["dihitung", "tanpa_takaran", "tanpa_data_gizi", "satuan_belum_didukung"])
        self.assertIn("baru 1 dari 4", teks_ringkas(h))

    def test_kosong(self) -> None:
        h = hitung_gizi_catatan([], PETA)
        self.assertFalse(h["lengkap"])
        self.assertIn("belum dapat dihitung", teks_ringkas(h))

    def test_katalog_asli_bila_sudah_terisi(self) -> None:
        path = Path(__file__).resolve().parents[1] / "data" / "katalog_bahan.json"
        katalog = json.loads(path.read_text(encoding="utf-8"))
        terisi = [b for b in katalog if "gizi_per_100g" in b]
        if not terisi:
            self.skipTest("katalog_bahan.json belum memuat gizi_per_100g")
        for b in terisi:
            self.assertEqual(set(b["gizi_per_100g"]), set(KUNCI_GIZI), b["id"])
            self.assertTrue(all(isinstance(v, (int, float)) and v >= 0 for v in b["gizi_per_100g"].values()), b["id"])


if __name__ == "__main__":
    unittest.main()
