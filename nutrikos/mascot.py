"""Komponen maskot interaktif pixel art 32x32 'Telur Ceplok' dengan mode Hero & Corner Glide."""

from typing import Any

import streamlit as st
from pathlib import Path
import re
from datetime import datetime
from functools import lru_cache
from zoneinfo import ZoneInfo

CONTEXT_MOOD_VERSION = 2
CONTEXT_MOODS = {"kepedasan", "kekenyangan", "kafein", "haus", "sehat_komplit"}


def contextual_mascot_info(info, meals, glasses, calories=0, target=None, pillars=0,
                           streak_days: int = 0, current_hour: int | None = None,
                           current_minute: int | None = None):
    """Ekspresi karakter dari catatan; tidak mengubah perhitungan atau menilai tubuh."""
    names = []
    for meal in meals:
        if isinstance(meal, dict):
            names.append(str(meal.get("nama_makanan", "")))
            names.extend(item["nama"] for item in meal.get("bahan_per_porsi", []))
        else:
            names.append(str(meal))
    words = set(re.findall(r"[^\W\d_]+", " ".join(names).casefold()))
    mood = None
    if words.intersection({"geprek", "sambal", "seblak", "pedas", "balado", "mercon", "rica", "cabe", "cabai"}):
        mood, label, message = "kepedasan", "Wah, menu pedas!", "Huu… menu pedas terdeteksi! Nikmati perlahan dan ambil jeda kalau terasa kurang nyaman."
    elif target and target > 0 and calories > target * 1.15:
        mood, label, message = "kekenyangan", "Si Ceplok Mengantuk", "Si Ceplok sedang mengantuk. Dengarkan kenyamanan tubuhmu; catatan angka tidak menentukan rasa kenyang."
    elif words.intersection({"kopi", "coffee", "americano", "latte", "espresso", "matcha"}):
        mood, label, message = "kafein", "Teman Nugas", "Ada kopi atau matcha di catatanmu. Sempatkan istirahat di sela tugas; kafein bukan pengganti tidur."
    elif meals and glasses <= 2:
        mood, label, message = "haus", "Jeda Minum", "Sudah sempat minum? Sediakan air di dekatmu dan catat jika ada yang belum masuk jurnal."
    elif pillars == 4:
        mood, label, message = "sehat_komplit", "Ragam Menu Tercatat", "Empat komponen Isi Piringku sudah tercatat. Senangnya melihat cerita menu yang beragam!"
    result = dict(info)
    if mood:
        result.update(state=mood, label_status=label, pesan_utama=message, daftar_tips=[message])
    elif result.get("state") == "idle":
        now = datetime.now(ZoneInfo("Asia/Jakarta")) if current_hour is None else None
        hour = now.hour if now else current_hour
        minute = now.minute if now else (current_minute or 0)
        clock = hour * 60 + minute
        greeting = None
        if 5 * 60 <= clock <= 9 * 60 + 30:
            greeting = "Selamat pagi! Ada waktu untuk sarapan praktis sebelum kuliah?"
        elif 11 * 60 + 30 <= clock <= 14 * 60:
            greeting = "Selamat siang! Sempatkan jeda makan siang yang nyaman di sela kuliah."
        elif clock >= 22 * 60 + 30 or clock <= 3 * 60:
            result["label_status"] = "Teman Begadang Nugas"
            greeting = "Masih nugas? Sempatkan istirahat dan air putih; kopi terlalu larut bisa mengganggu tidur."
        if greeting:
            result["pesan_utama"] = greeting
            result["daftar_tips"] = [greeting]
    return result

PALET_PIXEL: dict[str, str] = {
    "O": "#3E2723",  # Outline, mata, dan mulut (cokelat tua hangat)
    "W": "#FFFDF7",  # Putih telur utama
    "S": "#EFE6D5",  # Bayangan bawah putih telur
    "C": "#D99B52",  # Aksen pinggiran renyah tipis
    "Y": "#FFB300",  # Kuning telur utama
    "D": "#FB8C00",  # Bayangan bawah kuning telur
    "H": "#FFE57F",  # Kilau 2x2 pixel kiri atas kuning telur
    "L": "#FFFFFF",  # Kilau 1 pixel putih pada mata
    "B": "#FF8A80",  # Blush pipi 2x1 pixel
    "T": "#4FC3F7",  # Tetes keringat state warning
}

# Setiap sprite tepat berukuran 32 baris x 32 kolom.
SPRITE_CEPLOK: dict[str, tuple[str, ...]] = {
    "idle": (
        "................................",
        "................................",
        "................................",
        "................................",
        "..........OOOOOOOOOOOO..........",
        "........OOCWWWWWWWWWWCOO........",
        "......OOWWWWWWWWWWWWWWWWOO......",
        ".....OCWWWWWWWWWWWWWWWWWWCO.....",
        "....OWWWWWWWWWWWWWWWWWWWWWWO....",
        "...OWWWWWWWWYYYYYYYYWWWWWWWWO...",
        "...OWWWWWWYYYYYYYYYYYYWWWWWWO...",
        "..OCWWWWWYYHHYYYYYYYYYYWWWWWCO..",
        "..OWWWWWWYYHHYYYYYYYYYYWWWWWWO..",
        "..OWWWWWWYYYYYYYYYYYYYYWWWWWWO..",
        "OOOWWWWWWYYYLOYYYYLOYYYWWWWWWOOO",
        "OWWWWWWWWYYYOOYYYYOOYYYWWWWWWWWO",
        "OSWWWWWWWYYYOOYYYYOOYYYWWWWWWWSO",
        "OOOWWWWWWYYBBYYYOOYYYBBWWWWWWOOO",
        "..OWWWWWWYYYYYYYYYYYYYYWWWWWWO..",
        "..OSWWWWWYDDDDDDDDDDDDYWWWWWSO..",
        "..OCSSSSWWDDDDDDDDDDDDWWSSSSCO..",
        "...OSSSSWWWDDDDDDDDDDWWWSSSSO...",
        "...OCSSSSWWWWDDDDDDWWWWSSSSCO...",
        "....OSSSSSSWWWWWWWWWWSSSSSSO....",
        ".....OCSSSSSSSSSSSSSSSSSSCO.....",
        "......OOCCSSSSSSSSSSSSCCOO......",
        "........OOOOCCCCCCCCOOOO........",
        "............OOOOOOOO............",
        "................................",
        "................................",
        "................................",
        "................................",
    ),
    "idle_blink": (
        "................................",
        "................................",
        "................................",
        "................................",
        "..........OOOOOOOOOOOO..........",
        "........OOCWWWWWWWWWWCOO........",
        "......OOWWWWWWWWWWWWWWWWOO......",
        ".....OCWWWWWWWWWWWWWWWWWWCO.....",
        "....OWWWWWWWWWWWWWWWWWWWWWWO....",
        "...OWWWWWWWWYYYYYYYYWWWWWWWWO...",
        "...OWWWWWWYYYYYYYYYYYYWWWWWWO...",
        "..OCWWWWWYYHHYYYYYYYYYYWWWWWCO..",
        "..OWWWWWWYYHHYYYYYYYYYYWWWWWWO..",
        "..OWWWWWWYYYYYYYYYYYYYYWWWWWWO..",
        "OOOWWWWWWYYYYYYYYYYYYYYWWWWWWOOO",
        "OWWWWWWWWYYYOOYYYYOOYYYWWWWWWWWO",
        "OSWWWWWWWYYYYYYYYYYYYYYWWWWWWWSO",
        "OOOWWWWWWYYBBYYYOOYYYBBWWWWWWOOO",
        "..OWWWWWWYYYYYYYYYYYYYYWWWWWWO..",
        "..OSWWWWWYDDDDDDDDDDDDYWWWWWSO..",
        "..OCSSSSWWDDDDDDDDDDDDWWSSSSCO..",
        "...OSSSSWWWDDDDDDDDDDWWWSSSSO...",
        "...OCSSSSWWWWDDDDDDWWWWSSSSCO...",
        "....OSSSSSSWWWWWWWWWWSSSSSSO....",
        ".....OCSSSSSSSSSSSSSSSSSSCO.....",
        "......OOCCSSSSSSSSSSSSCCOO......",
        "........OOOOCCCCCCCCOOOO........",
        "............OOOOOOOO............",
        "................................",
        "................................",
        "................................",
        "................................",
    ),
    "happy": (
        "................................",
        "................................",
        "................................",
        "................................",
        "..........OOOOOOOOOOOO..........",
        "........OOCWWWWWWWWWWCOO........",
        "......OOWWWWWWWWWWWWWWWWOO......",
        ".....OCWWWWWWWWWWWWWWWWWWCO.....",
        "....OWWWWWWWWWWWWWWWWWWWWWWO....",
        "...OWWWWWWWWYYYYYYYYWWWWWWWWO...",
        "...OWWWWWWYYYYYYYYYYYYWWWWWWOOO.",
        "..OCWWWWWYYHHYYYYYYYYYYWWWWWWWWO",
        "..OWWWWWWYYHHYYYYYYYYYYWWWWWWWSO",
        "..OWWWWWWYYYYYYYYYYYYYYWWWWWWOOO",
        "OOOWWWWWWYYYOOYYYYOOYYYWWWWWWO..",
        "OWWWWWWWWYYOYYOYYOYYOYYWWWWWWO..",
        "OSWWWWWWWYYYYYYYYYYYYYYWWWWWWSO.",
        "OOOWWWWWWYYBBYOYYYYOBBYWWWWWWO..",
        "..OWWWWWWYYYYYOOOOYYYYYWWWWWWO..",
        "..OSWWWWWYDDDDDDDDDDDDYWWWWWSO..",
        "..OCSSSSWWDDDDDDDDDDDDWWSSSSCO..",
        "...OSSSSWWWDDDDDDDDDDWWWSSSSO...",
        "...OCSSSSWWWWDDDDDDWWWWSSSSCO...",
        "....OSSSSSSWWWWWWWWWWSSSSSSO....",
        ".....OCSSSSSSSSSSSSSSSSSSCO.....",
        "......OOCCSSSSSSSSSSSSCCOO......",
        "........OOOOCCCCCCCCOOOO........",
        "............OOOOOOOO............",
        "................................",
        "................................",
        "................................",
        "................................",
    ),
    "happy_wave": (
        "................................",
        "................................",
        "................................",
        "................................",
        "..........OOOOOOOOOOOO..........",
        "........OOCWWWWWWWWWWCOO........",
        "......OOWWWWWWWWWWWWWWWWOO......",
        ".....OCWWWWWWWWWWWWWWWWWWCO..OO.",
        "....OWWWWWWWWWWWWWWWWWWWWWWOOWWO",
        "...OWWWWWWWWYYYYYYYYWWWWWWWWWWWO",
        "...OWWWWWWYYYYYYYYYYYYWWWWWWWSO.",
        "..OCWWWWWYYHHYYYYYYYYYYWWWWWWOO.",
        "..OWWWWWWYYHHYYYYYYYYYYWWWWWWO..",
        "..OWWWWWWYYYYYYYYYYYYYYWWWWWWO..",
        "OOOWWWWWWYYYOOYYYYOOYYYWWWWWWO..",
        "OWWWWWWWWYYOYYOYYOYYOYYWWWWWWO..",
        "OSWWWWWWWYYYYYYYYYYYYYYWWWWWWSO.",
        "OOOWWWWWWYYBBYOYYYYOBBYWWWWWWO..",
        "..OWWWWWWYYYYYOOOOYYYYYWWWWWWO..",
        "..OSWWWWWYDDDDDDDDDDDDYWWWWWSO..",
        "..OCSSSSWWDDDDDDDDDDDDWWSSSSCO..",
        "...OSSSSWWWDDDDDDDDDDWWWSSSSO...",
        "...OCSSSSWWWWDDDDDDWWWWSSSSCO...",
        "....OSSSSSSWWWWWWWWWWSSSSSSO....",
        ".....OCSSSSSSSSSSSSSSSSSSCO.....",
        "......OOCCSSSSSSSSSSSSCCOO......",
        "........OOOOCCCCCCCCOOOO........",
        "............OOOOOOOO............",
        "................................",
        "................................",
        "................................",
        "................................",
    ),
    "hungry": (
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "..........OOOOOOOOOOOO..........",
        "........OOCWWWWWWWWWWCOO........",
        "......OOWWWWWWWWWWWWWWWWOO......",
        ".....OCWWWWWWWWWWWWWWWWWWCO.....",
        "....OWWWWWWWWWWWWWWWWWWWWWWO....",
        "...OWWWWWWWWWWWWWWWWWWWWWWWWO...",
        "...OWWWWWWWWYYYYYYYYWWWWWWWWO...",
        "..OCWWWWWWYYHHYYYYYYYYWWWWWWCO..",
        "..OWWWWWWYYYHHYYYYYYYYYWWWWWWO..",
        "..OWWWWWYYYYYYYYYYYYYYYYWWWWWO..",
        "..OWWWWWYYYYOOYYYYOOYYYYWWWWWO..",
        "OOOWWWWWYYYYLOYYYYLOYYYYWWWWWOOO",
        "OSWWWWWWYYYBBYYYYYYBBYYYWWWWWSO.",
        "OOOWWWWWYYYYYOOYYOOYYYYYWWWWWOOO",
        "..OSWWWWYYYYOYYOOYYOYYYYWWWWWSO.",
        "..OCSSSSWDDDDDDDDDDDDDDWSSSSCO..",
        "..OSSSSSWWDDDDDDDDDDDDWWSSSSSO..",
        "...OCSSSSWWWDDDDDDDDWWWSSSSCO...",
        "....OSSSSSSWWWWWWWWWWSSSSSSO....",
        ".....OCSSSSSSSSSSSSSSSSSSCO.....",
        "......OOCCSSSSSSSSSSSSCCOO......",
        "........OOOOCCCCCCCCOOOO........",
        "............OOOOOOOO............",
        "................................",
        "................................",
        "................................",
        "................................",
    ),
    "warning": (
        "................................",
        "................................",
        "................................",
        "................................",
        "..........OOOOOOOOOOOO..........",
        "........OOCWWWWWWWWWWCOO........",
        "......OOWWWWWWWWWWWWWWWWOO......",
        ".....OCWWWWWWWWWWWWWWWWWWCO.....",
        "....OWWWWWWWWWWWWWWWWWWTWWWO....",
        "...OWWWWWWWWYYYYYYYYWWTTWWWWWO..",
        "...OWWWWWWYYYYYYYYYYYYTTWWWWWO..",
        "..OCWWWWWYYHHYYYYYYYYYYTWWWWCO..",
        "..OWWWWWWYYHHYYYYYYYYYYWWWWWWO..",
        "..OWWWWWWYYYYYYYYYYYYYYWWWWWWO..",
        "OOOWWWWWWYYOYYYYYYYYOYYWWWWWWOOO",
        "OWWWWWWWWYYYOOYYYYOOYYYWWWWWWWWO",
        "OSWWWWWWWYYOYYYYYYYYOYYWWWWWWWSO",
        "OOOWWWWWWYYBBYYOOYYBBYYWWWWWWOOO",
        "..OWWWWWWYYYYYOYYOYYYYYWWWWWWO..",
        "..OSWWWWWYDDDDDDDDDDDDYWWWWWSO..",
        "..OCSSSSWWDDDDDDDDDDDDWWSSSSCO..",
        "...OSSSSWWWDDDDDDDDDDWWWSSSSO...",
        "...OCSSSSWWWWDDDDDDWWWWSSSSCO...",
        "....OSSSSSSWWWWWWWWWWSSSSSSO....",
        ".....OCSSSSSSSSSSSSSSSSSSCO.....",
        "......OOCCSSSSSSSSSSSSCCOO......",
        "........OOOOCCCCCCCCOOOO........",
        "............OOOOOOOO............",
        "................................",
        "................................",
        "................................",
        "................................",
    ),
}


def validasi_sprite_ceplok() -> None:
    """Memastikan seluruh sprite maskot berukuran tepat 32x32 dan memakai kode palet valid."""
    for nama, baris_list in SPRITE_CEPLOK.items():
        if len(baris_list) != 32:
            raise ValueError(f"Sprite {nama} harus memiliki 32 baris.")
        for nomor, baris in enumerate(baris_list):
            if len(baris) != 32:
                raise ValueError(f"Sprite {nama} baris {nomor} harus memiliki 32 kolom.")
            for karakter in baris:
                if karakter != "." and karakter not in PALET_PIXEL:
                    raise ValueError(f"Kode warna {karakter} pada sprite {nama} tidak dikenali.")


def render_svg_ceplok(nama_sprite: str = "idle", ukuran_px: int = 128,
                      pillars: int = 0, streak_days: int = 0) -> str:
    """Mengubah matriks 32x32 menjadi Inline SVG tajam dengan shape-rendering='crispEdges'."""
    contextual = nama_sprite in CONTEXT_MOODS
    if nama_sprite not in SPRITE_CEPLOK and not contextual:
        raise ValueError(f"Sprite maskot tidak ditemukan: {nama_sprite}.")
    grid = SPRITE_CEPLOK["idle" if contextual else nama_sprite]
    grid = [list(row) for row in grid]
    if contextual:
        for y in range(14, 19):
            for x in range(10, 22):
                grid[y][x] = "Y"
    elemen_rect: list[str] = []
    eyes = []
    for y, baris in enumerate(grid):
        x = 0
        while x < 32:
            kode = baris[x]
            if kode == ".":
                x += 1
                continue
            lebar = 1
            while x + lebar < 32 and baris[x + lebar] == kode:
                lebar += 1
            warna = PALET_PIXEL[kode]
            if contextual and kode in {"Y", "D"} and nama_sprite == "kepedasan":
                warna = "#F4A261" if kode == "Y" else "#E76F51"
            output = eyes if not contextual and kode in {"O", "L"} and 11 <= x <= 20 and 14 <= y <= 16 else elemen_rect
            output.append(f'<rect x="{x}" y="{y}" width="{lebar}" height="1" fill="{warna}"/>')
            x += lebar
    decoration = ""
    if contextual:
        sleepy = nama_sprite in {"kekenyangan", "haus"}
        eyes.append(f'<path d="M12 15h2v{1 if sleepy else 3}h-2z M18 15h2v{1 if sleepy else 3}h-2z" fill="#3E2723"/>')
        if not sleepy:
            eyes.append('<path d="M12 15h1v1h-1z M18 15h1v1h-1z" fill="#FFFDF7"/>')
        elemen_rect.append('<path d="M15 18h3v2h-3z" fill="#3E2723"/>' if nama_sprite == "kepedasan" else '<path d="M15 18h3v1h-3z" fill="#3E2723"/>')
        if nama_sprite in {"kepedasan", "haus"}:
            decoration = '<path class="ceplok-effect" d="M24 8h1v2h1v3h-3v-3h1z" fill="#7DD3FC"/>'
        elif nama_sprite == "kekenyangan":
            elemen_rect.append('<path d="M10 17h3v2h-3z M20 17h3v2h-3z" fill="#F4A261"/>')
            decoration = '<path class="ceplok-effect" d="M24 9h3v1h-1v1h-1v1h2v1h-3v-1h1v-1h1v-1h-2z M27 3h4v1h-1v1h-1v1h-1v1h3v1h-4V6h1V5h1V4h-2z" fill="#264653"/>'
        elif nama_sprite == "kafein":
            decoration = '<path class="ceplok-effect" d="M26 5h3l-2 3h2l-5 6 1-4h-2z" fill="#E9C46A"/>'
        else:
            decoration = '<path class="ceplok-effect" d="M5 8h1v2h2v1H6v2H5v-2H3v-1h2z M26 14h1v2h2v1h-2v2h-1v-2h-2v-1h2z" fill="#E9C46A"/>'
    steam = '<g class="ceplok-steam-pixel" fill="none" stroke="#FCFBF7" stroke-width=".7"><path d="M12 7V5h1V3"/><path class="steam-second" d="M19 7V5h1V3"/></g>'
    accessories = ""
    if pillars == 4:
        accessories += '<g id="acc-chef-hat" shape-rendering="crispEdges"><path d="M9 5V1h2v-2h3v-2h5v2h3v2h2v4z" fill="#FFFDF7" stroke="#264653" stroke-width=".8"/><path d="M10 4h13v2H10z" fill="#E9C46A"/></g>'
    if nama_sprite == "kafein":
        accessories += '<g id="acc-study-glasses" fill="none" stroke="#264653" stroke-width=".8"><path d="M10 14h5v4h-5z M17 14h5v4h-5z M15 15h2 M9 15H7 M22 15h2"/></g>'
    if streak_days >= 3:
        accessories += '<g id="acc-streak-pin" shape-rendering="crispEdges"><path d="M27 19h2v2h2v2h-2v2h-2v-2h-2v-2h2z" fill="#E9C46A" stroke="#264653" stroke-width=".6"/></g>'
    isi = "".join(elemen_rect) + '<g class="ceplok-eyes">' + "".join(eyes) + '</g>' + decoration + steam + accessories
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {-5 if pillars == 4 else 0} 32 {37 if pillars == 4 else 32}" '
        f'width="{ukuran_px}" height="{ukuran_px}" shape-rendering="crispEdges" '
        f'style="image-rendering: pixelated; display: block;" role="img" '
        f'aria-label="Maskot Telur Ceplok ({nama_sprite})">{isi}</svg>'
    )


@lru_cache(maxsize=24)
def semua_svg_ceplok(ukuran_px: int = 128, pillars: int = 0, streak_days: int = 0) -> dict[str, str]:
    """Menghasilkan kamus seluruh frame SVG maskot untuk disuplai ke komponen interaktif."""
    return {nama: render_svg_ceplok(nama, ukuran_px=ukuran_px, pillars=pillars, streak_days=streak_days)
            for nama in (*SPRITE_CEPLOK, *sorted(CONTEXT_MOODS))}


_HTML_MASKOT = """
<div id="ceplok-host" class="ceplok-host mode-corner" data-state="idle">
  <div id="ceplok-mover" class="ceplok-mover">
    <div id="ceplok-panel" class="ceplok-panel">
      <div class="ceplok-bubble" id="ceplok-bubble">
        <div class="ceplok-bubble-header">
          <span class="ceplok-badge" id="ceplok-badge">Si Ceplok</span>
          <button type="button" class="ceplok-min-btn" id="ceplok-min-btn" title="Sembunyikan sementara">−</button>
        </div>
        <div class="ceplok-msg" id="ceplok-msg">Memuat pengingat nutrisi...</div>
        <div class="ceplok-hint" id="ceplok-hint">Klik Si Ceplok untuk tips acak anak kos!</div>
      </div>

      <div class="ceplok-stage-area">
        <div class="ceplok-steam" aria-hidden="true">
          <span class="steam-wisp w1"></span>
          <span class="steam-wisp w2"></span>
          <span class="steam-wisp w3"></span>
        </div>
        <button type="button" class="ceplok-avatar-btn" id="ceplok-avatar-btn" title="Klik Si Ceplok untuk lompat & ganti tips nutrisi!">
          <div class="ceplok-sprite-wrap" id="ceplok-sprite-wrap"></div>
          <span class="ceplok-click-particles" id="ceplok-click-particles" aria-hidden="true"><span>♥</span><span>✦</span><span>♥</span></span>
        </button>
        <div class="ceplok-skillet-stage" id="ceplok-skillet-stage" aria-hidden="true">
          <svg viewBox="0 0 280 74" width="268" height="70" xmlns="http://www.w3.org/2000/svg">
            <!-- Gagang kayu wajan -->
            <rect x="200" y="16" width="70" height="13" rx="6.5" fill="#B4692E" stroke="#264653" stroke-width="2.5"/>
            <rect x="206" y="19" width="52" height="4" rx="2" fill="#DF9F5B" opacity="0.7"/>
            <circle cx="260" cy="22.5" r="2.5" fill="#264653"/>
            <!-- Badan wajan besi hangat -->
            <ellipse cx="122" cy="18" rx="84" ry="13" fill="#5D4037" stroke="#264653" stroke-width="2.8"/>
            <ellipse cx="122" cy="19" rx="74" ry="9" fill="#432C25"/>
            <path d="M40 18 Q45 44 75 46 L169 46 Q199 44 204 18 Z" fill="#4E342E" stroke="#264653" stroke-width="2.8"/>
            <!-- Api hangat lembut & kompor kos mini -->
            <ellipse cx="122" cy="49" rx="46" ry="5" fill="#FFB300" opacity="0.65"/>
            <rect x="64" y="48" width="116" height="20" rx="8" fill="#F5EBE0" stroke="#264653" stroke-width="2.6"/>
            <rect x="74" y="53" width="66" height="10" rx="4" fill="#EFE5D1" stroke="#C8B69E" stroke-width="1.5"/>
            <circle cx="162" cy="58" r="6" fill="#E76F51" stroke="#264653" stroke-width="2"/>
            <line x1="162" y1="54" x2="162" y2="58" stroke="#FCFBF7" stroke-width="1.8" stroke-linecap="round"/>
          </svg>
        </div>
      </div>
    </div>

    <button type="button" class="ceplok-restore-btn" id="ceplok-restore-btn" hidden title="Buka kembali asisten Si Ceplok">
      <span class="ceplok-mini-icon" id="ceplok-mini-icon"></span>
      <span class="ceplok-restore-text" id="ceplok-restore-text">Si Ceplok</span>
    </button>
  </div>
</div>
"""

_CSS_MASKOT = """
:host {
  display: block;
  overflow: visible;
  margin: 0;
  padding: 0;
}

.ceplok-host,
.ceplok-host * {
  box-sizing: border-box;
}

.ceplok-host {
  font-family: "Plus Jakarta Sans", "Segoe UI", system-ui, sans-serif;
  user-select: none;
  overflow: visible;
}

/* Mode B: Widget Melayang Pojok Kanan Bawah (76px) */
.ceplok-host.mode-corner {
  height: 0;
  overflow: visible;
}

.ceplok-host.mode-corner .ceplok-mover {
  position: fixed;
  right: 24px;
  bottom: 24px;
  z-index: 999;
  pointer-events: none;
  transform-origin: bottom right;
}

.ceplok-host.mode-corner .ceplok-panel {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 8px;
  pointer-events: auto;
}

.ceplok-host.mode-corner .ceplok-skillet-stage,
.ceplok-host.mode-corner .ceplok-steam {
  display: none !important;
}

.ceplok-host.mode-corner .ceplok-bubble {
  width: min(286px, calc(100vw - 48px));
  border-radius: 16px 16px 4px 16px;
}

.ceplok-host.mode-corner .ceplok-bubble::after {
  right: 28px;
}

/* Mode A: Hero Stage di Kolom Kiri Beranda (168px, pas di dalam kolom) */
:host {
  width: 100%;
  max-width: 100%;
  box-sizing: border-box;
}

.ceplok-host.mode-hero {
  width: 100%;
  max-width: 100%;
  min-height: 290px;
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 6px 6px 8px;
  overflow: visible;
}

.ceplok-host.mode-hero .ceplok-mover {
  position: relative;
  width: 100%;
  max-width: 100%;
  margin: 0 auto;
  z-index: 25;
  pointer-events: auto;
  transform-origin: center bottom;
}

.ceplok-host.mode-hero .ceplok-panel {
  width: 100%;
  max-width: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
}

.ceplok-host.mode-hero .ceplok-min-btn {
  display: none !important;
}

.ceplok-host.mode-hero .ceplok-bubble {
  width: 100%;
  max-width: 100%;
  border-radius: 16px;
  text-align: center;
  padding: 10px 13px;
  word-wrap: break-word;
  overflow-wrap: break-word;
}

.ceplok-host.mode-hero .ceplok-msg {
  font-size: 12.4px;
  line-height: 1.44;
}

.ceplok-host.mode-hero .ceplok-stage-area,
.ceplok-host.mode-hero .ceplok-avatar-btn,
.ceplok-host.mode-hero .ceplok-sprite-wrap {
  width: 100%;
  max-width: 245px;
  display: block;
  margin: 0 auto;
}

.ceplok-host.mode-hero .ceplok-sprite-wrap svg {
  width: 100%;
  max-width: 245px;
  height: auto;
  aspect-ratio: 1 / 1;
  margin: 4px auto 8px auto;
  display: block;
  image-rendering: pixelated;
}

.ceplok-host.mode-hero .ceplok-skillet-stage {
  margin-top: -34px;
  max-width: 100%;
}

.ceplok-host.mode-hero .ceplok-skillet-stage svg {
  width: 248px;
  height: 64px;
  max-width: 100%;
}

.ceplok-host.mode-hero .ceplok-bubble-header {
  justify-content: center;
}

.ceplok-host.mode-hero .ceplok-bubble::after {
  left: 50%;
  right: auto;
  transform: translateX(-50%) rotate(45deg);
}

.ceplok-panel[hidden],
.ceplok-restore-btn[hidden] {
  display: none !important;
}

/* Speech Bubble Cozy Pixel-Sanctuary */
.ceplok-bubble {
  position: relative;
  background: rgba(255, 253, 247, 0.97);
  color: #264653;
  border: 2.5px solid #264653;
  box-shadow: 0 10px 24px rgba(62, 39, 35, 0.14), 3px 3px 0 #264653;
  padding: 10px 13px;
  transition: transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1);
}

.ceplok-bubble::after {
  content: "";
  position: absolute;
  bottom: -8px;
  width: 12px;
  height: 12px;
  background: #FCFBF7;
  border-right: 2.5px solid #264653;
  border-bottom: 2.5px solid #264653;
  transform: rotate(45deg);
}

.ceplok-bubble.pop {
  transform: translateY(-4px) scale(1.015);
}

.ceplok-bubble-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 5px;
}

.ceplok-badge {
  font-size: 11px;
  font-weight: 800;
  padding: 3px 9px;
  border-radius: 999px;
  border: 2px solid #264653;
  background: #FDE68A;
  color: #264653;
  letter-spacing: 0.2px;
}

.ceplok-host[data-state="happy"] .ceplok-badge {
  background: #BBF7D0;
}

.ceplok-host[data-state="warning"] .ceplok-badge {
  background: #FED7AA;
}

.ceplok-host[data-state="hungry"] .ceplok-badge {
  background: #FECACA;
}

.ceplok-min-btn {
  width: 24px;
  height: 24px;
  border-radius: 999px;
  line-height: 18px;
  font-weight: 800;
  font-size: 14px;
  background: #EFE5D1;
  color: #264653;
  border: 2px solid #264653;
  cursor: pointer;
  padding: 0;
  transition: all 0.2s ease;
}

.ceplok-min-btn:hover {
  background: #E76F51;
  color: #FCFBF7;
  transform: scale(1.08);
}

.ceplok-msg {
  font-size: 13px;
  line-height: 1.46;
  color: #264653;
  font-weight: 600;
}

.ceplok-hint {
  margin-top: 5px;
  font-size: 11px;
  color: #8D6E63;
  font-weight: 700;
}

.ceplok-stage-area {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.ceplok-avatar-btn {
  position: relative;
  z-index: 3;
  background: transparent;
  border: none;
  padding: 2px;
  cursor: pointer;
  pointer-events: auto;
  filter: drop-shadow(0 6px 10px rgba(62, 39, 35, 0.22));
  transition: transform 0.22s cubic-bezier(0.34, 1.56, 0.64, 1);
}

.ceplok-avatar-btn:hover {
  transform: translateY(-3px) scale(1.04);
}

.ceplok-skillet-stage {
  margin-top: -26px;
  z-index: 2;
  pointer-events: none;
  filter: drop-shadow(0 8px 14px rgba(62, 39, 35, 0.2));
}

/* Uap hangat lembut di atas wajan pada Beranda */
.ceplok-steam {
  position: absolute;
  top: -10px;
  display: flex;
  gap: 18px;
  pointer-events: none;
  z-index: 1;
}

.steam-wisp {
  width: 8px;
  height: 22px;
  border-radius: 999px;
  background: rgba(255, 253, 247, 0.72);
  filter: blur(2px);
  animation: steamRise 2.6s ease-in-out infinite;
}

.steam-wisp.w2 { animation-delay: 0.8s; height: 26px; }
.steam-wisp.w3 { animation-delay: 1.6s; }

@keyframes steamRise {
  0% { transform: translateY(8px) scale(0.8); opacity: 0; }
  50% { opacity: 0.75; }
  100% { transform: translateY(-18px) scale(1.25); opacity: 0; }
}

.ceplok-sprite-wrap {
  image-rendering: pixelated;
  transform-origin: center bottom;
}

/* Animasi Perpindahan Kolom Kiri Hero <-> Pojok Kanan Bawah */
@keyframes glideToCorner {
  0% {
    transform: translate(calc(-56vw + 90px), calc(-30vh + 40px)) scale(1.68);
    opacity: 0.92;
  }
  100% {
    transform: translate(0, 0) scale(1);
    opacity: 1;
  }
}

@keyframes glideToCenter {
  0% {
    transform: translate(44vw, 22vh) scale(0.6);
    opacity: 0.88;
  }
  100% {
    transform: translate(0, 0) scale(1);
    opacity: 1;
  }
}

.ceplok-mover.glide-to-corner {
  animation: glideToCorner 0.65s cubic-bezier(0.22, 1, 0.36, 1) both;
}

.ceplok-mover.glide-to-center {
  animation: glideToCenter 0.65s cubic-bezier(0.22, 1, 0.36, 1) both;
}

/* Animasi 4 state ekspresi */
.ceplok-host[data-state="idle"] .ceplok-sprite-wrap {
  animation: ceplokBreathing 2.2s steps(2, end) infinite;
}

.ceplok-host[data-state="happy"] .ceplok-sprite-wrap {
  animation: ceplokHappyBounce 0.75s steps(3, end) infinite alternate;
}

.ceplok-host[data-state="hungry"] .ceplok-sprite-wrap {
  animation: ceplokHungryDroop 1.8s ease-in-out infinite;
}

.ceplok-host[data-state="warning"] .ceplok-sprite-wrap {
  animation: ceplokWarningWobble 0.55s steps(2, end) infinite;
}

.ceplok-sprite-wrap.jumping {
  animation: ceplokClickJump 0.38s cubic-bezier(0.22, 1, 0.36, 1) 1 !important;
}

@keyframes ceplokBreathing {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-3px); }
}

@keyframes ceplokHappyBounce {
  0% { transform: translateY(0) scale(1); }
  100% { transform: translateY(-7px) scale(1.03); }
}

@keyframes ceplokHungryDroop {
  0%, 100% { transform: translateY(0) scaleY(1); }
  50% { transform: translateY(2px) scaleY(0.95) scaleX(1.04); }
}

@keyframes ceplokWarningWobble {
  0%, 100% { transform: translateX(0) rotate(0deg); }
  25% { transform: translateX(-3px) rotate(-3deg); }
  75% { transform: translateX(3px) rotate(3deg); }
}

@keyframes ceplokClickJump {
  0% { transform: translateY(0) scale(1); }
  40% { transform: translateY(-16px) scale(1.08); }
  75% { transform: translateY(2px) scale(0.96); }
  100% { transform: translateY(0) scale(1); }
}

.ceplok-restore-btn {
  pointer-events: auto;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  background: #FCFBF7;
  color: #264653;
  border: 2.5px solid #264653;
  border-radius: 999px;
  box-shadow: 0 6px 16px rgba(62, 39, 35, 0.16), 2px 2px 0 #264653;
  padding: 6px 14px;
  cursor: pointer;
  font-family: inherit;
  font-size: 12.5px;
  font-weight: 800;
  transition: all 0.25s cubic-bezier(0.34, 1.56, 0.64, 1);
}

.ceplok-restore-btn:hover {
  background: #FDE68A;
  transform: translateY(-2px);
}

.ceplok-mini-icon svg {
  width: 30px;
  height: 30px;
  display: block;
}
"""

_CSS_MASKOT += """
@keyframes fadeInSoft {from {opacity:0;transform:translateY(4px);} to {opacity:1;transform:translateY(0);}}
.ceplok-bubble {border-color:#E9C46A;box-shadow:0 5px 16px #26465310;animation:fadeInSoft 0.28s ease both;}
.ceplok-msg.fade-soft {animation:fadeInSoft 0.28s ease both;}
.ceplok-host.mode-hero .ceplok-skillet-stage,
.ceplok-host.mode-hero .ceplok-steam {display:none;}
@media(prefers-reduced-motion:reduce) {
 .ceplok-host *, .ceplok-host *::before {animation:none!important;transition:none!important;}
}
"""

_JS_MASKOT = """
const instanceMap = new WeakMap();

export default function(component) {
  const { data, parentElement, setStateValue } = component;
  const host = parentElement.querySelector("#ceplok-host");
  const mover = parentElement.querySelector("#ceplok-mover");
  const panel = parentElement.querySelector("#ceplok-panel");
  const bubble = parentElement.querySelector("#ceplok-bubble");
  const badge = parentElement.querySelector("#ceplok-badge");
  const msg = parentElement.querySelector("#ceplok-msg");
  const spriteWrap = parentElement.querySelector("#ceplok-sprite-wrap");
  const avatarBtn = parentElement.querySelector("#ceplok-avatar-btn");
  const particles = parentElement.querySelector("#ceplok-click-particles");
  const minBtn = parentElement.querySelector("#ceplok-min-btn");
  const restoreBtn = parentElement.querySelector("#ceplok-restore-btn");
  const miniIcon = parentElement.querySelector("#ceplok-mini-icon");
  const restoreText = parentElement.querySelector("#ceplok-restore-text");

  if (!host || !mover || !panel || !spriteWrap || !avatarBtn) {
    return () => {};
  }

  let ctx = instanceMap.get(parentElement);
  if (!ctx) {
    ctx = {
      minimized: false,
      tipIndex: 0,
      lastSignature: "",
      lastTransitionSeq: -1,
    };
    instanceMap.set(parentElement, ctx);
  }

  const mode = (data && data.mode) === "hero" ? "hero" : "corner";
  const transition = (data && data.transition) || "none";
  const transitionSeq = Number((data && data.transition_seq) || 0);
  const state = (data && data.state) || "idle";
  const labelStatus = (data && data.label_status) || "Si Ceplok";
  const pesanUtama = (data && data.pesan_utama) || "Jangan lupa makan bergizi seimbang hari ini ya!";
  const tips = Array.isArray(data && data.daftar_tips) && data.daftar_tips.length > 0
    ? data.daftar_tips
    : [pesanUtama];
  const sprites = mode === "hero"
    ? ((data && data.hero_sprites) || {})
    : ((data && data.corner_sprites) || {});
  const miniSprites = (data && data.mini_sprites) || {};

  if (typeof (data && data.minimized) === "boolean" && ctx.lastSignature === "") {
    ctx.minimized = data.minimized;
  }

  host.className = "ceplok-host mode-" + mode;
  host.setAttribute("data-state", state);
  badge.textContent = "Si Ceplok · " + labelStatus;
  restoreText.textContent = labelStatus;

  const shouldGlide = ctx.lastTransitionSeq !== transitionSeq && transition !== "none";
  ctx.lastTransitionSeq = transitionSeq;

  const signature = mode + "::" + state + "::" + pesanUtama + "::" + String(data.poke_seq || 0);
  if (ctx.lastSignature !== signature) {
    ctx.lastSignature = signature;
    ctx.tipIndex = 0;
    msg.textContent = pesanUtama;
    msg.classList.remove("fade-soft");
    void msg.offsetWidth;
    msg.classList.add("fade-soft");
    spriteWrap.classList.remove("greeting");
    void spriteWrap.offsetWidth;
    if (data && data.poke) spriteWrap.classList.add("greeting");
  }

  const renderSpriteFrame = (frameName) => {
    const cacheTag = mode + ":" + frameName + ":" + String(data.pillars || 0) + ":" + String(data.streak_days || 0);
    const svgMarkup = sprites[frameName] || sprites[state] || sprites["idle"] || "";
    if (spriteWrap.dataset.frame !== cacheTag) {
      spriteWrap.innerHTML = svgMarkup;
      spriteWrap.dataset.frame = cacheTag;
    }
    const miniMarkup = miniSprites[state] || miniSprites["idle"] || "";
    if (miniIcon.dataset.frame !== cacheTag) {
      miniIcon.innerHTML = miniMarkup;
      miniIcon.dataset.frame = cacheTag;
    }
  };

  renderSpriteFrame(state);

  const syncVisibility = () => {
    const hiddenNow = mode === "corner" && ctx.minimized;
    panel.hidden = hiddenNow;
    restoreBtn.hidden = !hiddenNow;
  };
  syncVisibility();

  // Posisi aktual tetap tersedia ketika komponen berpindah container Streamlit.
  // Hanya koordinat visual yang disimpan, tanpa data akun atau makanan.
  let motion = null;
  const rememberPosition = () => {
    if (!avatarBtn.isConnected || panel.hidden || (motion && motion.playState === "running")) return;
    const rect = avatarBtn.getBoundingClientRect();
    window.__nutrikosCeplokPosition = {x:rect.x+rect.width/2, y:rect.y+rect.height/2, width:rect.width};
  };
  const layoutFrame = requestAnimationFrame(() => {
    const previous = window.__nutrikosCeplokPosition;
    const rect = avatarBtn.getBoundingClientRect();
    const bounds = mover.getBoundingClientRect();
    rememberPosition();
    if (shouldGlide && previous && !panel.hidden && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
      mover.style.transformOrigin = `${rect.x+rect.width/2-bounds.x}px ${rect.y+rect.height/2-bounds.y}px`;
      motion = mover.animate([
        {transform:`translate(${previous.x-rect.x-rect.width/2}px, ${previous.y-rect.y-rect.height/2}px) scale(${previous.width/rect.width})`},
        {transform:'translate(0,0) scale(1)'}
      ], {duration:650,easing:'cubic-bezier(0.22,1,0.36,1)'});
      motion.onfinish = rememberPosition;
    }
  });
  window.addEventListener('resize', rememberPosition);
  window.addEventListener('scroll', rememberPosition, true);

  minBtn.onclick = () => {
    ctx.minimized = true;
    syncVisibility();
    setStateValue("minimized", true);
  };

  restoreBtn.onclick = () => {
    ctx.minimized = false;
    syncVisibility();
    setStateValue("minimized", false);
  };

  spriteWrap.onanimationend = (event) => {
    if (event.animationName === "ceplokPoke") {
      spriteWrap.classList.remove("jumping", "greeting");
    }
  };
  avatarBtn.onclick = () => {
    particles.classList.remove("burst");
    void particles.offsetWidth;
    particles.classList.add("burst");
    spriteWrap.classList.remove("jumping");
    void spriteWrap.offsetWidth;
    spriteWrap.classList.add("jumping");

    if (tips.length > 1) {
      let kandidat = Math.floor(Math.random() * tips.length);
      if (kandidat === ctx.tipIndex) {
        kandidat = (kandidat + 1) % tips.length;
      }
      ctx.tipIndex = kandidat;
      msg.textContent = tips[ctx.tipIndex];
    } else {
      msg.textContent = tips[0];
    }

    bubble.classList.add("pop");
    bubble.onanimationend = () => bubble.classList.remove("pop");
  };

  return () => {
    cancelAnimationFrame(layoutFrame);
    window.removeEventListener('resize', rememberPosition);
    window.removeEventListener('scroll', rememberPosition, true);
    if (motion) motion.cancel();
  };
}
"""

# Komponen memakai shadow DOM: muat aturan animasi yang sama dari stylesheet aplikasi.
_CSS_MASKOT += (Path(__file__).resolve().parents[1] / "assets" / "sanctuary.css").read_text(encoding="utf-8").split("/* CEPLOK_CONTEXT_MOTION */", 1)[1]

validasi_sprite_ceplok()
_HERO_SPRITE_CACHE = semua_svg_ceplok(ukuran_px=245)
_CORNER_SPRITE_CACHE = semua_svg_ceplok(ukuran_px=76)
_MINI_SPRITE_CACHE = semua_svg_ceplok(ukuran_px=30)

_KOMPONEN_CEPLOK = st.components.v2.component(
    "nutrikos_maskot_telur_ceplok",
    html=_HTML_MASKOT,
    css=_CSS_MASKOT,
    js=_JS_MASKOT,
    isolate_styles=True,
)


def tampilkan_maskot_ceplok(
    info_maskot: dict[str, Any],
    *,
    mode: str = "corner",
    transisi: str = "none",
    urutan_transisi: int = 0,
    key: str = "maskot_telur_ceplok",
    pillars: int = 0,
    streak_days: int = 0,
) -> None:
    """Merender Si Ceplok pada panggung wajan Beranda (128px) atau asisten pojok kanan bawah (76px)."""
    state_tersimpan = st.session_state.get(key, {})
    minimized = bool(state_tersimpan.get("minimized", False)) if isinstance(state_tersimpan, dict) else False
    hero_sprites = semua_svg_ceplok(245, pillars, streak_days)
    corner_sprites = semua_svg_ceplok(76, pillars, streak_days)
    mini_sprites = semua_svg_ceplok(30, pillars, streak_days)
    _KOMPONEN_CEPLOK(
        key=key,
        data={
            "mode": mode,
            "poke": bool(info_maskot.get("poke")),
            "poke_seq": info_maskot.get("poke_seq", 0),
            "transition": transisi,
            "transition_seq": urutan_transisi,
            "state": info_maskot["state"],
            "pillars": pillars,
            "streak_days": streak_days,
            "label_status": info_maskot["label_status"],
            "pesan_utama": info_maskot["pesan_utama"],
            "daftar_tips": info_maskot["daftar_tips"],
            "hero_sprites": hero_sprites,
            "corner_sprites": corner_sprites,
            "mini_sprites": mini_sprites,
            "minimized": minimized,
        },
        on_minimized_change=lambda: None,
    )
