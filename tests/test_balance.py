"""Pengujian Isi Piringku, penyeimbang mingguan, dan maskot pixel Si Ceplok."""

import unittest
from pathlib import Path

from nutrikos.balance import (analisis_mingguan, buat_contoh_mingguan, evaluasi_4s5s_harian,
                              sapaan_waktu_wib, status_maskot_ceplok)
from nutrikos.core import buat_entri, hitung_target_harian
from nutrikos.mascot import PALET_PIXEL, SPRITE_CEPLOK, render_svg_ceplok, validasi_sprite_ceplok
from nutrikos.storage import muat_katalog


class TestBalanceDanMaskot(unittest.TestCase):
    """Memastikan aturan Isi Piringku, deteksi makanan berlebih, menu besok, dan state maskot akurat."""

    def setUp(self) -> None:
        """Memuat katalog proyek dan menyiapkan target profil deterministik."""
        path_katalog = Path(__file__).resolve().parents[1] / "data" / "katalog_makanan.json"
        self.katalog = muat_katalog(path_katalog)
        self.peta = {m["id_makanan"]: m for m in self.katalog}
        profil = {
            "nama": "Mahasiswa Kos",
            "jenis_kelamin": "Pria",
            "usia": 19,
            "berat_kg": 62.0,
            "tinggi_cm": 170.0,
            "tingkat_aktivitas": "Aktivitas Ringan (1.375)",
            "tujuan": "Pertahankan BB",
        }
        self.target = hitung_target_harian(profil)

    def test_evaluasi_4s5s_kosong_dan_lengkap(self) -> None:
        """Memeriksa perhitungan skor 0/4 hingga 4/4 komponen Isi Piringku."""
        kosong = evaluasi_4s5s_harian([], self.katalog)
        self.assertEqual(kosong["jumlah_terpenuhi"], 0)
        self.assertEqual(len(kosong["belum_terpenuhi"]), 4)

        entri_lengkap = [
            buat_entri(self.peta["MKN-012"], 1.0),  # Makanan Pokok, Lauk Pauk, Sayur-mayur
            buat_entri(self.peta["MKN-015"], 1.0),  # Buah-buahan
            buat_entri(self.peta["MKN-016"], 1.0),  # Susu
        ]
        lengkap = evaluasi_4s5s_harian(entri_lengkap, self.katalog)
        self.assertEqual(lengkap["jumlah_terpenuhi"], 4)
        self.assertEqual(lengkap["belum_terpenuhi"], [])
        self.assertGreater(lengkap["total_serat_gram"], 6.0)

    def test_minggu_dominan_ayam_wajib_serat_besok(self) -> None:
        """Konsumsi ayam/gorengan seminggu memicu mode wajib serat (sayur & buah) untuk besok."""
        riwayat = buat_contoh_mingguan("2026-12-05", self.katalog)
        hasil = analisis_mingguan(riwayat, "2026-12-05", self.target, self.katalog)
        self.assertTrue(hasil["mode_wajib_serat_besok"])
        self.assertGreater(len(hasil["makanan_perlu_dikurangi"]), 0)
        self.assertGreater(len(hasil["menu_penyeimbang_besok"]), 0)
        for rekom in hasil["menu_penyeimbang_besok"]:
            komp = rekom.get("komponen_4s5s", [])
            serat = float(rekom.get("serat_gram", 0.0))
            self.assertTrue("Sayur-mayur" in komp or "Buah-buahan" in komp or serat >= 3.0)
            self.assertNotIn(rekom["id_makanan"], hasil["id_dibatasi_besok"])

    def test_minggu_seimbang_tidak_memicu_peringatan_gorengan(self) -> None:
        """Pola makan tinggi sayur, buah, dan lauk rendah minyak memberi skor mingguan tinggi."""
        riwayat = {
            "2026-12-03": [
                buat_entri(self.peta["MKN-012"], 1.0),
                buat_entri(self.peta["MKN-019"], 2.0),
                buat_entri(self.peta["MKN-023"], 2.0),
                buat_entri(self.peta["MKN-016"], 1.0),
                buat_entri(self.peta["MKN-025"], 1.0),
            ],
            "2026-12-04": [
                buat_entri(self.peta["MKN-013"], 1.0),
                buat_entri(self.peta["MKN-020"], 2.0),
                buat_entri(self.peta["MKN-024"], 2.0),
                buat_entri(self.peta["MKN-028"], 1.0),
                buat_entri(self.peta["MKN-014"], 1.0),
            ],
        }
        hasil = analisis_mingguan(riwayat, "2026-12-05", self.target, self.katalog)
        self.assertFalse(hasil["mode_wajib_serat_besok"])
        self.assertEqual(hasil["makanan_perlu_dikurangi"], [])
        self.assertGreaterEqual(hasil["skor_mingguan"], 75.0)

    def test_empat_ekspresi_maskot_ceplok(self) -> None:
        """Memeriksa transisi state maskot: hungry, warning, idle, dan happy."""
        minggu_kosong = analisis_mingguan({}, "2026-12-05", self.target, self.katalog)

        # 1. Hungry ketika belum ada input makanan
        eval_kosong = evaluasi_4s5s_harian([], self.katalog)
        m_hungry = status_maskot_ceplok([], self.target, eval_kosong, minggu_kosong, jam_wib=8)
        self.assertEqual(m_hungry["state"], "hungry")
        self.assertIn("Selamat pagi", m_hungry["pesan_utama"])

        # 2. Warning ketika makan tinggi kalori/ayam tanpa sayur & buah
        entri_tanpa_sayur = [buat_entri(self.peta["MKN-001"], 3.5)]
        eval_tanpa_sayur = evaluasi_4s5s_harian(entri_tanpa_sayur, self.katalog)
        m_warning = status_maskot_ceplok(entri_tanpa_sayur, self.target, eval_tanpa_sayur, minggu_kosong, jam_wib=13)
        self.assertEqual(m_warning["state"], "warning")

        # 3. Idle ketika sedang menuju target (70-<90%) dan sudah ada sayur/buah
        entri_idle = [
            buat_entri(self.peta["MKN-012"], 2.0),  # 840 kkal
            buat_entri(self.peta["MKN-025"], 2.0),  # 520 kkal
            buat_entri(self.peta["MKN-020"], 1.5),  # 270 kkal -> total 1630 kkal (~74.4%)
        ]
        eval_idle = evaluasi_4s5s_harian(entri_idle, self.katalog)
        m_idle = status_maskot_ceplok(entri_idle, self.target, eval_idle, minggu_kosong, jam_wib=16)
        self.assertEqual(m_idle["state"], "idle")

        # 4. Happy ketika kalori ideal (90-110%) dan >=4 komponen Isi Piringku termasuk sayur/buah
        entri_happy = [
            buat_entri(self.peta["MKN-012"], 2.0),  # 840 kkal (Pokok, Lauk, Sayur)
            buat_entri(self.peta["MKN-013"], 1.5),  # 675 kkal (Sayur, Lauk)
            buat_entri(self.peta["MKN-015"], 2.0),  # 200 kkal (Buah)
            buat_entri(self.peta["MKN-016"], 2.5),  # 325 kkal (Susu) -> total 2040 kkal (~93.2%)
        ]
        eval_happy = evaluasi_4s5s_harian(entri_happy, self.katalog)
        m_happy = status_maskot_ceplok(entri_happy, self.target, eval_happy, minggu_kosong, jam_wib=20)
        self.assertEqual(m_happy["state"], "happy")
        self.assertEqual(sapaan_waktu_wib(20), "Selamat malam")

    def test_spesifikasi_svg_pixel_32x32(self) -> None:
        """Memastikan grid 32x32 crispEdges dan seluruh warna spesifikasi PDF digunakan."""
        validasi_sprite_ceplok()
        self.assertEqual(set(SPRITE_CEPLOK), {"idle", "idle_blink", "happy", "happy_wave", "hungry", "warning"})
        svg_idle = render_svg_ceplok("idle")
        svg_warning = render_svg_ceplok("warning")
        self.assertIn('viewBox="0 0 32 32"', svg_idle)
        self.assertIn('shape-rendering="crispEdges"', svg_idle)
        for warna_wajib in ("#3E2723", "#FFFDF7", "#EFE6D5", "#D99B52", "#FFB300", "#FB8C00", "#FFE57F", "#FF8A80"):
            self.assertIn(warna_wajib, svg_idle)
        self.assertIn("#4FC3F7", svg_warning)
        self.assertEqual(len(PALET_PIXEL), 10)


if __name__ == "__main__":
    unittest.main()
