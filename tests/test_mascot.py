"""Prioritas ekspresi, SVG dan kontrak animasi CSS Si Ceplok."""
import unittest
from copy import deepcopy
from xml.etree import ElementTree

from nutrikos.mascot import contextual_mascot_info, render_svg_ceplok, semua_svg_ceplok, _CSS_MASKOT, _JS_MASKOT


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
