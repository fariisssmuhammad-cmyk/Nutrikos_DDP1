"""Prioritas ekspresi, SVG dan kontrak animasi CSS Si Ceplok."""
import unittest
from copy import deepcopy
from xml.etree import ElementTree

from nutrikos.mascot import contextual_mascot_info, render_svg_ceplok, semua_svg_ceplok, _CSS_MASKOT, _JS_MASKOT
from nutrikos.sanctuary import current_streak, drink_with_ceplok
from unittest.mock import patch


class TestContextMascot(unittest.TestCase):
    def mood(self, names=(), glasses=3, calories=0, target=1000, pillars=0):
        base = {"state": "idle", "label_status": "Si Ceplok", "pesan_utama": "Halo", "daftar_tips": ["Halo"]}
        before = deepcopy(base)
        result = contextual_mascot_info(base, [{"nama_makanan": name} for name in names], glasses, calories, target, pillars)
        self.assertEqual(base, before)
        return result["state"]

    def test_priority_and_keywords(self):
        for word in ("GEPREK", "sambal", "seblak", "pedas", "balado", "mercon", "rica", "cabe", "cabai"):
            self.assertEqual(self.mood([word, "kopi"], 0, 1200, pillars=5), "kepedasan")
        self.assertEqual(self.mood(["kopi"], 0, 1151, pillars=5), "kekenyangan")
        for word in ("KOPI", "coffee", "americano", "latte", "espresso", "matcha"):
            self.assertEqual(self.mood([word], 0, 1150, pillars=5), "kafein")
        self.assertEqual(self.mood(["nasi"], 2, pillars=5), "haus")
        self.assertEqual(self.mood(["nasi"], 3, pillars=5), "sehat_komplit")
        self.assertEqual(self.mood(["nasi"], 3, 1150), "idle")
        self.assertEqual(self.mood([], 0), "idle")
        for target in (None, 0):
            self.assertEqual(self.mood(["nasi"], 3, 2000, target), "idle")

    def test_svg_valid_for_every_mood(self):
        frames = semua_svg_ceplok(245)
        for mood, svg in frames.items():
            with self.subTest(mood=mood):
                root = ElementTree.fromstring(svg)
                self.assertEqual(root.attrib["viewBox"], "0 0 32 32")
                self.assertEqual(root.attrib["width"], "245")
                self.assertIn('class="ceplok-eyes"', svg)
        self.assertIn("#F4A261", render_svg_ceplok("kepedasan"))
        self.assertIn("#7DD3FC", render_svg_ceplok("haus"))
        self.assertNotEqual(frames["kafein"], frames["sehat_komplit"])

    def test_css_animation_without_idle_timers(self):
        for name in ("ceplokIdle", "ceplokBlink", "ceplokSteam", "ceplokPoke"):
            self.assertIn("@keyframes " + name, _CSS_MASKOT)
        self.assertIn("prefers-reduced-motion", _CSS_MASKOT)
        self.assertNotIn("setInterval", _JS_MASKOT)
        self.assertNotIn("setTimeout", _JS_MASKOT)
        self.assertIn("max-width: 245px", _CSS_MASKOT)

    def test_accessories_independent_and_svg_single_line(self):
        chef = render_svg_ceplok("idle", pillars=5)
        study = render_svg_ceplok("kafein")
        streak = render_svg_ceplok("idle", streak_days=3)
        combined = render_svg_ceplok("kafein", pillars=5, streak_days=3)
        for svg in (chef, study, streak, combined):
            ElementTree.fromstring(svg)
            self.assertFalse(any(line.startswith("    ") for line in svg.splitlines()))
        self.assertIn('id="acc-chef-hat"', chef)
        self.assertIn('viewBox="0 -5 32 37"', chef)
        self.assertIn('id="acc-study-glasses"', study)
        self.assertIn('id="acc-streak-pin"', streak)
        for name in ("acc-chef-hat", "acc-study-glasses", "acc-streak-pin"):
            self.assertIn(f'id="{name}"', combined)
        self.assertNotIn('id="acc-chef-hat"', render_svg_ceplok("idle"))
        self.assertNotIn('id="acc-streak-pin"', render_svg_ceplok("idle", streak_days=2))

    def test_time_of_day_only_overrides_idle(self):
        info = {"state": "idle", "label_status": "Si Ceplok", "pesan_utama": "Halo", "daftar_tips": ["Halo"]}
        for hour, minute, keyword in ((5, 0, "sarapan"), (9, 30, "sarapan"),
                                      (11, 30, "makan siang"), (14, 0, "makan siang"),
                                      (22, 30, "nugas"), (3, 0, "nugas")):
            result = contextual_mascot_info(info, [], 0, current_hour=hour, current_minute=minute)
            self.assertIn(keyword, result["pesan_utama"])
        self.assertEqual(contextual_mascot_info(info, [], 0, current_hour=4)["pesan_utama"], "Halo")
        spicy = contextual_mascot_info(info, ["seblak"], 0, current_hour=23)
        self.assertEqual(spicy["state"], "kepedasan")
        self.assertNotIn("nugas", spicy["pesan_utama"])
        self.assertIn("ceplokClickParticle", _CSS_MASKOT)
        self.assertIn("ceplok-click-particles", _JS_MASKOT)

    def test_quick_water_and_streak_are_date_scoped(self):
        data = {"riwayat_log": {"2026-12-01": [{}], "2026-12-02": [{}],
                                "2026-12-03": [{}], "2026-12-05": [{}]}}
        self.assertEqual(current_streak(data, "2026-12-03"), 3)
        self.assertEqual(current_streak(data, "2026-12-05"), 1)
        state = {}
        with patch("nutrikos.sanctuary.st.session_state", state):
            drink_with_ceplok("2026-12-03")
            drink_with_ceplok("2026-12-03")
        self.assertEqual(state["hydration_by_date"], {"2026-12-03": 2})
        self.assertEqual(state["ceplok_poke_counts"]["2026-12-03"], 2)
        self.assertIn("segar", state["ceplok_messages"]["2026-12-03"])
