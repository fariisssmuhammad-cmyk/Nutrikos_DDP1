"""Batas indikator kalender; perhitungan core tetap dipakai apa adanya."""
from pathlib import Path
import unittest
from nutrikos.sanctuary import FOLDER_SPECS, day_status, journey_statistics, maps_url


class TestCalendar(unittest.TestCase):
    def test_folder_palette_and_css_transitions(self):
        expected = {
            "Profil": ("#2A9D8F", "folder01", "FOLDER 01 · Profil & Target Gizi"),
            "Catatan Makanan": ("#E76F51", "folder02", "FOLDER 02 · Catatan Makanan"),
            "Penyeimbang Gizi": ("#8AB17D", "folder03", "FOLDER 03 · Penyeimbang Gizi"),
            "Analisis & Riwayat": ("#F4A261", "folder04", "FOLDER 04 · Analisis & Riwayat"),
        }
        for page, (color, stage, label) in expected.items():
            self.assertEqual(FOLDER_SPECS[page]["color"], color)
            self.assertEqual(FOLDER_SPECS[page]["stage"], stage)
            self.assertEqual(FOLDER_SPECS[page]["tab_label"], label)
        css = (Path(__file__).resolve().parents[1] / "assets" / "sanctuary.css").read_text(encoding="utf-8")
        for token in (
            "@keyframes folderSheetEnter",
            "@keyframes folderTabSlide",
            "folder-stage--beranda",
            "folder-stage--folder01",
            "folder-stage--folder02",
            "folder-stage--folder03",
            "folder-stage--folder04",
            "border-radius:0 22px 22px 22px",
            "prefers-reduced-motion:reduce",
        ):
            self.assertIn(token, css)
        self.assertNotIn(".st-key-folder_header_profil", css)

    def test_home_folder_cards_bottom_aligned_buttons(self):
        css = (Path(__file__).resolve().parents[1] / "assets" / "sanctuary.css").read_text(encoding="utf-8")
        for token in (
            ".st-key-home_folder_row",
            "justify-content:space-between!important",
            "min-height:2.8em;line-height:1.4",
            "margin-top:auto!important;padding-top:12px!important",
        ):
            self.assertIn(token, css)

    def test_sidebar_expand_button_remains_visible_and_clickable(self):
        import re
        css = (Path(__file__).resolve().parents[1] / "assets" / "sanctuary.css").read_text(encoding="utf-8")
        # stHeader dan stToolbar tidak boleh diberi display:none karena menampung tombol pembuka sidebar.
        for block in re.findall(r"([^{]+)\{([^}]*)\}", css):
            selectors, body = block[0], block[1].replace(" ", "").lower()
            if '"stheader"' in selectors.lower() or '"sttoolbar"' in selectors.lower():
                if "sttoolbaractions" not in selectors.lower():
                    self.assertNotIn("display:none", body)
        for token in (
            '[data-testid="stHeader"]',
            '[data-testid="stExpandSidebarButton"]',
            '[data-testid="stSidebarCollapsedControl"]',
            '[data-testid="collapsedControl"]',
            "pointer-events:none!important",
            "pointer-events:auto!important",
            "z-index:999999!important",
            "background:#264653!important",
            "border:1.5px solid #F4A261!important",
            "background:#2A9D8F!important",
        ):
            self.assertIn(token, css)
    def test_maps_links_and_safe_search(self):
        for link in ("https://maps.app.goo.gl/example", "https://www.google.com/maps/place/Depok"):
            self.assertEqual(maps_url(link), link)
        for location in ("Kantin UI & Kopi", "javascript:alert(1)", "https://google.com.evil.test/maps"):
            self.assertTrue(maps_url(location).startswith("https://www.google.com/maps/search/?api=1&query="))

    def test_journey_stats_portions_streak_and_empty(self):
        from copy import deepcopy
        first = self.entries(600)
        first[0]["porsi"] = 2
        data = {"riwayat_log": {"2026-12-01": first, "2026-12-02": self.entries(300),
                                "2026-12-04": self.entries(900), "2026-12-05": []}}
        before = deepcopy(data)
        result = journey_statistics(data, [])
        self.assertEqual((result["days"], result["streak"], result["portions"]), (3, 2, 4))
        self.assertEqual(result["calories"], 600)
        self.assertEqual(result["pillars"], 4)
        self.assertEqual(result["favorites"][0][1]["count"], 3)
        self.assertEqual(len(result["history"]), 3)
        self.assertEqual(data, before)
        self.assertEqual(journey_statistics({"riwayat_log": {}}, [])["calories"], 0)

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
