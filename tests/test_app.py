"""Pengujian alur Streamlit dengan AppTest dan unittest, tanpa browser atau data asli."""

import importlib.util
import os
import tempfile
import unittest
from datetime import date
from pathlib import Path
from typing import Any
from unittest.mock import patch

UI_TERSEDIA = importlib.util.find_spec("streamlit") is not None and importlib.util.find_spec("plotly") is not None


@unittest.skipUnless(UI_TERSEDIA, "Pasang requirements.txt untuk menguji antarmuka.")
class TestApp(unittest.TestCase):
    """Memeriksa alur utama dari profil hingga penyimpanan, grafik, dan penyeimbang mingguan."""

    def setUp(self) -> None:
        """Mengisolasi file pengguna agar pengujian tidak menyentuh catatan nyata."""
        from streamlit.testing.v1 import AppTest

        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        env = patch.dict(os.environ, {"NUTRIKOS_DATA_DIR": self.tmp.name})
        env.start()
        self.addCleanup(env.stop)
        self.app_path = Path(__file__).resolve().parents[1] / "app.py"
        self.at = AppTest.from_file(str(self.app_path), default_timeout=30).run()
        self.assertEqual(len(self.at.exception), 0)
        # Dashboard kini memerlukan akun; seluruh pemeriksaan fitur lama tetap berlaku.
        self.at.text_input(key="signup_name").set_value("Penguji NutriKos")
        self.at.text_input(key="signup_username").set_value("penguji")
        self.at.text_input(key="signup_password").set_value("password-pengujian")
        self.tombol("Buat akun").click().run()
        self.assertEqual(len(self.at.exception), 0)

    def tombol(self, label: str) -> Any:
        """Mencari tombol berdasarkan label supaya tes tidak bergantung urutan tampilan."""
        return next(tombol for tombol in self.at.button if tombol.label == label)

    def test_tema_setelah_hot_reload_modul(self) -> None:
        """Modul lama di sys.modules maupun paket tidak boleh memutus tema baru."""
        import nutrikos
        import sys
        from types import ModuleType
        stale = ModuleType("nutrikos.sanctuary")
        stale.__dict__.update(sys.modules["nutrikos.sanctuary"].__dict__)
        stale.__dict__.pop("kitchen_theme_css", None)
        stale.CSS = "<style>.stApp {background:white;}</style>"
        with patch.object(nutrikos, "sanctuary", stale):
            with patch.dict(sys.modules, {"nutrikos.sanctuary": stale}):
                self.at.run()
        self.assertEqual(len(self.at.exception), 0)
        self.assertTrue(any("data:image/" in h.value and ";base64," in h.value
                            for h in self.at.get("html")))

    def test_refresh_session_dan_logout(self) -> None:
        """Sesi browser baru memulihkan akun dari URL; URL lama gagal setelah logout."""
        from streamlit.testing.v1 import AppTest
        from nutrikos import accounts
        token = self.at.session_state["session_token"]
        self.assertIn(self.at.query_params["session"], (token, [token]))
        self.assertEqual(accounts.resolve_session_token(Path(self.tmp.name), token)["username"], "penguji")
        refreshed = AppTest.from_file(str(self.app_path), default_timeout=30)
        refreshed.query_params["session"] = token
        refreshed.run()
        self.assertEqual(len(refreshed.exception), 0)
        self.assertEqual(refreshed.session_state["account"]["username"], "penguji")
        next(b for b in refreshed.button if b.label == "Keluar / Ganti Akun").click().run()
        self.assertEqual(len(refreshed.exception), 0)
        self.assertNotIn("session", refreshed.query_params)
        self.assertIsNone(accounts.resolve_session_token(Path(self.tmp.name), token))
        expired = AppTest.from_file(str(self.app_path), default_timeout=30)
        expired.query_params["session"] = token
        expired.run()
        self.assertEqual(len(expired.exception), 0)
        self.assertEqual(len(expired.sidebar.radio), 0)
        self.assertNotIn("session", expired.query_params)
        self.assertTrue(any(b.label == "Masuk" for b in expired.button))

    def test_tanpa_token_tetap_login(self) -> None:
        from streamlit.testing.v1 import AppTest
        fresh = AppTest.from_file(str(self.app_path), default_timeout=30).run()
        self.assertEqual(len(fresh.exception), 0)
        self.assertEqual(len(fresh.sidebar.radio), 0)
        self.assertTrue(any(b.label == "Masuk" for b in fresh.button))

    def test_gallery_selection_location_and_avatar_delete(self):
        import io
        from PIL import Image
        from nutrikos import accounts
        root = Path(self.tmp.name)
        account = self.at.session_state["account"]
        # Saat belum ada lokasi sama sekali, Kartu 04 menampilkan mini-map cozy & pesan kosong.
        initial_md = "\n".join(m.value for m in self.at.markdown)
        self.assertIn("04 · JEJAK KULINER —", initial_md)
        self.assertIn("📍 Lokasi tempat makan", initial_md)
        self.assertIn('viewBox="0 0 320 122"', initial_md)
        self.assertIn("🧭 Peta Kuliner", initial_md)
        self.assertIn("Belum ada lokasi tempat makan.", initial_md)
        self.assertIn("🗺️ Lihat di Google Maps", initial_md)
        for m in self.at.markdown:
            if "<svg" in m.value:
                self.assertFalse(any(line.startswith("    ") for line in m.value.splitlines()))
        self.assertTrue(any(b.label == "+ Isi / Ubah Lokasi" for b in self.at.button))
        image = io.BytesIO()
        Image.new("RGB", (12, 12), "orange").save(image, "PNG")
        accounts.add_photo(root, account, image.getvalue(), "Cerita pertama", "Nasi", "2026-12-01", "Kantin UI & Kopi")
        accounts.add_photo(root, account, image.getvalue(), "Cerita kedua", "Buah", "2026-12-02")
        items = accounts.journal(root, account)
        # Berkas lama tanpa field location juga tetap terbaca, dan Kartu 04 fallback ke lokasi terbaru.
        del items[1]["location"]
        accounts.atomic_json(accounts.account_dir(root, account) / "journal.json", items)
        self.at.run()
        self.assertEqual(self.at.session_state["selected_journal_photo_id"], items[1]["id"])
        fallback_md = " ".join(m.value for m in self.at.markdown)
        self.assertIn("Kantin UI &amp; Kopi", fallback_md)
        self.assertIn("Tercatat pada momen: Nasi", fallback_md)
        self.assertIn("query=Kantin+UI+%26+Kopi", fallback_md)
        self.at.button(key=f"photo_thumb_{items[0]['id']}").click().run()
        self.assertEqual(len(self.at.exception), 0)
        html = " ".join(h.value for h in self.at.get("html"))
        md = " ".join(m.value for m in self.at.markdown)
        self.assertIn("Cerita pertama", html)
        self.assertIn("query=Kantin+UI+%26+Kopi", md)
        self.assertIn('target="_blank"', md)
        self.assertTrue(self.at.button(key=f"photo_thumb_{items[1]['id']}"))
        self.at.button(key=f"location_open_{items[0]['id']}").click().run()
        self.at.text_input(key=f"location_value_{items[0]['id']}").set_value("https://maps.app.goo.gl/example")
        self.tombol("Simpan Lokasi").click().run()
        self.assertEqual(accounts.journal(root, account)[0]["location"], "https://maps.app.goo.gl/example")
        self.assertTrue(any('href="https://maps.app.goo.gl/example"' in m.value for m in self.at.markdown))
        self.at.button(key=f"photo_thumb_{items[1]['id']}").click().run()
        self.assertTrue(any(b.label == "+ Isi / Ubah Lokasi" for b in self.at.button))
        # Pastikan input opsional lokasi tersedia pada form cerita makan di halaman Catatan Makanan.
        self.contoh()
        self.at.sidebar.button(key="nav_2").click().run()
        loc_input = self.at.text_input(key="photo_location")
        self.assertEqual(loc_input.label, "Lokasi / Nama Tempat Makan (opsional)")
        self.assertEqual(loc_input.placeholder, "Contoh: Kantin Fasilkom UI, Depok")
        token = self.at.query_params["session"]
        updated = accounts.update_avatar(root, account, image.getvalue())
        self.at.session_state["account"] = updated
        self.at.sidebar.button(key="nav_1").click().run()
        self.assertTrue(any('alt="Foto profil"' in h.value for h in self.at.get("html")))
        self.tombol("🗑️ Hapus Foto Profil").click().run()
        self.assertEqual(len(self.at.exception), 0)
        self.assertEqual(self.at.session_state["account"]["avatar"], "")
        self.assertEqual(self.at.query_params["session"], token)
        self.assertFalse(any('alt="Foto profil"' in h.value for h in self.at.get("html")))

    def test_panduan_multi_toggle_dan_metrik_tanggal(self) -> None:
        """Panduan multi-toggle terpisah dari jurnal; metrik mengikuti tanggal aktif."""
        from copy import deepcopy
        # Akun tanpa profil tetap dapat membuka panduan tanpa pembagian nol.
        self.at.button(key="guide_toggle_calories").click().run()
        self.assertEqual(len(self.at.exception), 0)
        self.assertTrue(any("Mifflin" in h.value for h in self.at.get("html")))
        self.at.button(key="guide_toggle_pillars").click().run()
        self.assertTrue(any("Mifflin" in h.value for h in self.at.get("html")))
        self.assertEqual(set(self.at.session_state["open_guide_keys"]), {"calories", "pillars"})
        self.assertTrue(any("25 g/hari" in h.value for h in self.at.get("html")))
        self.at.button(key="guide_toggle_calories").click().run()
        self.assertEqual(self.at.session_state["open_guide_keys"], ["pillars"])
        self.contoh()
        self.at.sidebar.button(key="nav_2").click().run()
        self.tombol("Tambahkan makanan").click().run()
        self.at.sidebar.button(key="nav_0").click().run()
        before = deepcopy(self.at.session_state["data"])
        self.assertTrue(any("520 /" in h.value for h in self.at.get("html")))
        self.assertTrue(any("1 hari tercatat" in h.value for h in self.at.get("html")))
        self.at.button(key="guide_toggle_weekly").click().run()
        self.assertEqual(len(self.at.exception), 0)
        self.assertTrue(any("tujuh hari terakhir" in h.value for h in self.at.get("html")))
        self.assertEqual(self.at.session_state["data"], before)
        self.at.sidebar.date_input[0].set_value(date(2020, 1, 1)).run()
        self.assertTrue(any("0 /" in h.value for h in self.at.get("html")))
        self.assertTrue(any("0 hari tercatat" in h.value for h in self.at.get("html")))

    def test_login_cached_sebelum_perubahan_nutlor(self) -> None:
        """Proses lama harus mengganti gate lama, bukan hanya lolos pada proses baru."""
        from streamlit.testing.v1 import AppTest
        from nutrikos import accounts, account_ui
        old_lock = accounts._LOCK
        with patch.object(accounts, "DEMO_IDENTITY_VERSION", 0):
            with patch.object(account_ui, "DEMO_IDENTITY_VERSION", 0):
                with patch.object(account_ui, "gate", side_effect=AssertionError("Gate login lama masih dipakai")):
                    fresh = AppTest.from_file(str(self.app_path), default_timeout=30).run()
                    self.assertEqual(len(fresh.exception), 0)
                    self.assertTrue(any(b.label == "⚡ Masuk Cepat (Akun Demo: NUTLOR)" for b in fresh.button))
                    self.assertTrue(any("ASISTEN GIZI ANAK KOS" in h.value for h in fresh.get("html")))
                    self.assertIs(accounts._LOCK, old_lock)

    def contoh(self) -> None:
        """Mengaktifkan profil contoh melalui interaksi pengguna."""
        self.tombol("Coba profil contoh").click().run()
        self.assertEqual(len(self.at.exception), 0)

    def test_meal_builder_saves_to_active_date(self):
        from nutrikos import accounts
        from nutrikos.storage import muat_pengguna
        self.contoh()
        self.at.sidebar.button(key="nav_2").click().run()
        self.at.sidebar.date_input[0].set_value(date(2024, 3, 12)).run()
        next(w for w in self.at.multiselect if w.label == "Pilih bahan penyusun").set_value(["BHN-001"]).run()
        next(w for w in self.at.text_input if w.label == "Nama hidangan").set_value("Nasi uji")
        self.at.number_input(key="berat_BHN-001").set_value(150.0).run()
        self.tombol("Simpan hidangan ke catatan").click().run()
        self.assertFalse(self.at.exception)
        account_folder = accounts.account_dir(Path(self.tmp.name), self.at.session_state["account"])
        saved, _ = muat_pengguna(account_folder / "nutrition.json")
        entry, = saved["riwayat_log"]["2024-03-12"]
        self.assertEqual(entry["kalori_kkal"], 270)
        self.assertEqual(entry["komponen_isi_piringku"], ["Makanan Pokok"])
        self.assertEqual(entry["bahan_per_porsi"][0]["gram"], 150)
        self.assertFalse(self.at.session_state["dirty"])

    def test_profil_log_edit_hapus_dan_grafik(self) -> None:
        """Menguji porsi, rerun tanpa duplikasi, identitas entri, serta halaman grafik."""
        self.contoh()
        self.at.sidebar.button(key="nav_2").click().run()
        self.at.number_input[0].set_value(0.5)
        self.tombol("Tambahkan makanan").click().run()
        self.assertEqual(len(self.at.exception), 0)
        tanggal = self.at.sidebar.date_input[0].value.isoformat()
        entri = self.at.session_state["data"]["riwayat_log"][tanggal]
        self.assertEqual(entri[0]["kalori_kkal"], 260)
        self.at.run()
        self.assertEqual(len(self.at.session_state["data"]["riwayat_log"][tanggal]), 1)
        porsi_baru = next(n for n in self.at.number_input if n.label == "Porsi baru")
        porsi_baru.set_value(2.0)
        self.tombol("Ubah porsi").click().run()
        self.assertEqual(self.at.session_state["data"]["riwayat_log"][tanggal][0]["kalori_kkal"], 1040)
        self.at.sidebar.button(key="nav_4").click().run()
        self.assertEqual(len(self.at.exception), 0)
        self.assertEqual(len(self.at.get("plotly_chart")), 2)
        self.at.sidebar.button(key="nav_2").click().run()
        self.tombol("Hapus entri terpilih").click().run()
        self.assertEqual(self.at.session_state["data"]["riwayat_log"][tanggal], [])

    def test_profile_results_are_grouped_and_submit_saves(self) -> None:
        from nutrikos import accounts
        from nutrikos.storage import muat_pengguna
        self.at.sidebar.button(key="nav_1").click().run()
        self.assertEqual(len(self.at.exception), 0)
        self.assertTrue(any(h.value == "Identitas & Foto Profil Akun" for h in self.at.subheader))
        self.tombol("Hitung & gunakan profil").click().run()
        self.assertEqual(len(self.at.exception), 0)
        headings = [h.value for h in self.at.subheader]
        self.assertIn("Target Energi Harian", headings)
        self.assertIn("Target Makronutrien & Serat", headings)
        self.assertTrue(any("Kartu Warga Kos" in h for h in headings))
        self.assertEqual(len(self.at.metric), 13)
        self.assertFalse(self.at.session_state["dirty"])
        path = accounts.account_dir(Path(self.tmp.name), self.at.session_state["account"]) / "nutrition.json"
        saved, _ = muat_pengguna(path)
        self.assertEqual(saved["profil"], self.at.session_state["data"]["profil"])

    def test_tanggal_simpan_dan_buka_kembali(self) -> None:
        """Memastikan dua tanggal terpisah dan sesi baru membaca JSON tersimpan."""
        from streamlit.testing.v1 import AppTest

        self.contoh()
        self.at.sidebar.button(key="nav_2").click().run()
        self.at.sidebar.date_input[0].set_value(date(2026, 11, 23)).run()
        self.tombol("Tambahkan makanan").click().run()
        self.at.sidebar.date_input[0].set_value(date(2026, 11, 24)).run()
        self.tombol("Tambahkan makanan").click().run()
        self.tombol("Simpan semua perubahan").click().run()
        self.assertEqual(len(self.at.exception), 0)
        baru = AppTest.from_file(str(self.app_path), default_timeout=30).run()
        self.assertEqual(len(baru.exception), 0)
        baru.text_input(key="login_username").set_value("penguji")
        baru.text_input(key="login_password").set_value("password-pengujian")
        next(b for b in baru.button if b.label == "Masuk").click().run()
        self.assertEqual(len(baru.exception), 0)
        self.assertEqual(len(baru.session_state["data"]["riwayat_log"]), 2)
        self.assertEqual(baru.session_state["data"]["profil"]["nama"], "Mahasiswa Kos")

    def test_manual_invalid_dan_nol_energi(self) -> None:
        """Nama kosong ditolak, air putih dapat dicatat, dan diagram nol tidak menyebabkan error."""
        self.contoh()
        self.at.sidebar.button(key="nav_2").click().run()
        self.tombol("Tambahkan manual").click().run()
        self.assertGreater(len(self.at.error), 0)
        self.at.text_input[0].set_value("Air putih manual")
        self.tombol("Tambahkan manual").click().run()
        self.assertEqual(len(self.at.exception), 0)
        self.at.sidebar.button(key="nav_4").click().run()
        self.assertEqual(len(self.at.exception), 0)
        self.assertEqual(len(self.at.get("plotly_chart")), 1)

    def test_penyeimbang_mingguan_dan_jadwal_besok(self) -> None:
        """Simulasi minggu anak kos mengisi riwayat 6 hari dan dapat menjadwalkan menu serat besok."""
        self.contoh()
        self.at.sidebar.button(key="nav_3").click().run()
        self.assertEqual(len(self.at.exception), 0)
        self.tombol("Muat contoh minggu anak kos (dominan ayam)").click().run()
        self.assertEqual(len(self.at.exception), 0)
        self.assertEqual(len(self.at.session_state["data"]["riwayat_log"]), 6)
        self.assertEqual(len(self.at.get("plotly_chart")), 2)
        tombol_besok = next(b for b in self.at.button if b.label.startswith("+ Jadwalkan besok"))
        tombol_besok.click().run()
        self.assertEqual(len(self.at.exception), 0)
        self.assertEqual(len(self.at.session_state["data"]["riwayat_log"]), 7)

    def test_keluar_demo_dan_isolasi_akun(self) -> None:
        """Keluar menyimpan perubahan; demo tidak mewarisi catatan akun pribadi."""
        self.contoh()
        self.at.sidebar.button(key="nav_2").click().run()
        self.tombol("Tambahkan makanan").click().run()
        self.tombol("Keluar / Ganti Akun").click().run()
        self.assertEqual(len(self.at.exception), 0)
        self.assertEqual(len(self.at.sidebar.radio), 0)
        self.tombol("⚡ Masuk Cepat (Akun Demo: NUTLOR)").click().run()
        self.assertEqual(len(self.at.exception), 0)
        self.assertEqual(self.at.session_state["account"]["name"], "NUTLOR")
        self.assertEqual(self.at.session_state["data"]["profil"]["nama"], "NUTLOR")
        # Sesi demo yang masih terbuka juga memperbarui nama profil lama.
        token = self.at.session_state["session_token"]
        self.at.session_state["account"]["name"] = "Faris Muhammad"
        self.at.session_state["data"]["profil"]["nama"] = "Faris Muhammad"
        self.at.run()
        self.assertEqual(self.at.session_state["account"]["name"], "NUTLOR")
        self.assertEqual(self.at.session_state["data"]["profil"]["nama"], "NUTLOR")
        self.assertEqual(self.at.session_state["session_token"], token)
        self.assertIn("session", self.at.query_params)
        self.assertEqual(len(self.at.session_state["data"]["riwayat_log"]), 6)
        self.tombol("Keluar / Ganti Akun").click().run()
        self.at.text_input(key="login_username").set_value("penguji")
        self.at.text_input(key="login_password").set_value("wrong")
        self.tombol("Masuk").click().run()
        self.assertGreater(len(self.at.error), 0)
        self.assertEqual(len(self.at.sidebar.radio), 0)
        self.at.text_input(key="login_password").set_value("password-pengujian")
        self.tombol("Masuk").click().run()
        self.assertEqual(len(self.at.exception), 0)
        self.assertEqual(self.at.session_state["account"]["username"], "penguji")
        self.assertIn("session", self.at.query_params)
        self.assertEqual(len(self.at.session_state["data"]["riwayat_log"]), 1)

    def test_calendar_callback_and_journal_gallery(self) -> None:
        """Tanggal kalender tersinkron dan jurnal akun tampil di Beranda serta galeri."""
        import io
        from PIL import Image
        from nutrikos import accounts
        self.contoh()
        image = io.BytesIO()
        Image.new("RGB", (8, 8), "green").save(image, "PNG")
        accounts.add_photo(Path(self.tmp.name), self.at.session_state["account"],
                           image.getvalue(), "Cerita uji <script>", "Nasi uji", "2026-12-01")
        self.at.run()
        self.assertEqual(len(self.at.exception), 0)
        self.assertTrue(any("Nasi uji" in h.value for h in self.at.get("html")))
        # Callback komponen membaca tanggal sebelum date_input sidebar dirender.
        from nutrikos.sanctuary import select_calendar_day
        state = {"health_calendar": {"selected": "2026-12-01"}}
        with patch("nutrikos.sanctuary.st.session_state", state):
            select_calendar_day()
        self.assertEqual(state["active_date"], date(2026, 12, 1))
        self.at.sidebar.button(key="nav_4").click().run()
        self.assertEqual(len(self.at.exception), 0)
        self.assertTrue(any("Galeri cerita makan" in h.value for h in self.at.subheader))

    def test_physical_folder_tabs_and_color_consistency(self) -> None:
        """Setiap halaman folder menampilkan tab warna resmi tanpa blok kode indentasi dan kembali ke Beranda."""
        self.contoh()
        expected_tabs = (
            ("nav_1", "profil", "#2A9D8F", "FOLDER 01 · Profil &amp; Target Gizi"),
            ("nav_2", "catatan", "#E76F51", "FOLDER 02 · Catatan Makanan"),
            ("nav_3", "mingguan", "#8AB17D", "FOLDER 03 · Penyeimbang Gizi"),
            ("nav_4", "analisis", "#F4A261", "FOLDER 04 · Analisis &amp; Riwayat"),
        )
        for nav_key, slug, color, escaped_label in expected_tabs:
            self.at.sidebar.button(key=nav_key).click().run()
            self.assertEqual(len(self.at.exception), 0)
            self.assertEqual(self.at.sidebar.button(key=nav_key).proto.type, "primary")
            md_values = [m.value for m in self.at.markdown]
            ear_blocks = [v for v in md_values if "active-folder-ear" in v]
            self.assertEqual(len(ear_blocks), 1)
            self.assertIn(f"background:{color}", ear_blocks[0])
            self.assertIn(escaped_label, ear_blocks[0])
            self.assertFalse(any(line.startswith("    ") for line in ear_blocks[0].splitlines()))
            self.assertTrue(self.at.button(key=f"kembali_beranda_{slug}"))
        self.at.button(key="kembali_beranda_analisis").click().run()
        self.assertEqual(len(self.at.exception), 0)
        self.assertEqual(self.at.session_state["nav_halaman"], "Beranda")
        beranda_md = "\n".join(m.value for m in self.at.markdown)
        for color in ("#2A9D8F", "#E76F51", "#8AB17D", "#F4A261"):
            self.assertIn(f"color:{color}", beranda_md)


if __name__ == "__main__":
    unittest.main()
