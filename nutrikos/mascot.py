"""Komponen maskot interaktif pixel art 32x32 'Telur Ceplok' menggunakan Streamlit CCv2."""

from typing import Any

import streamlit as st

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


def render_svg_ceplok(nama_sprite: str = "idle", ukuran_px: int = 88) -> str:
    """Mengubah matriks 32x32 menjadi Inline SVG tajam dengan shape-rendering='crispEdges'."""
    if nama_sprite not in SPRITE_CEPLOK:
        raise ValueError(f"Sprite maskot tidak ditemukan: {nama_sprite}.")
    grid = SPRITE_CEPLOK[nama_sprite]
    elemen_rect: list[str] = []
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
            elemen_rect.append(f'<rect x="{x}" y="{y}" width="{lebar}" height="1" fill="{warna}"/>')
            x += lebar
    isi = "".join(elemen_rect)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" '
        f'width="{ukuran_px}" height="{ukuran_px}" shape-rendering="crispEdges" '
        f'style="image-rendering: pixelated; display: block;" role="img" '
        f'aria-label="Maskot Telur Ceplok ({nama_sprite})">{isi}</svg>'
    )


def semua_svg_ceplok(ukuran_px: int = 88) -> dict[str, str]:
    """Menghasilkan kamus seluruh frame SVG maskot untuk disuplai ke komponen interaktif."""
    return {nama: render_svg_ceplok(nama, ukuran_px=ukuran_px) for nama in SPRITE_CEPLOK}


_HTML_MASKOT = """
<div id="ceplok-floating" class="ceplok-floating" data-state="idle">
  <div id="ceplok-panel" class="ceplok-panel">
    <div class="ceplok-bubble" id="ceplok-bubble">
      <div class="ceplok-bubble-header">
        <span class="ceplok-badge" id="ceplok-badge">Si Ceplok</span>
        <button type="button" class="ceplok-min-btn" id="ceplok-min-btn" title="Sembunyikan sementara">_</button>
      </div>
      <div class="ceplok-msg" id="ceplok-msg">Memuat pengingat nutrisi...</div>
      <div class="ceplok-hint">Klik Si Ceplok untuk tips acak!</div>
    </div>
    <button type="button" class="ceplok-avatar-btn" id="ceplok-avatar-btn" title="Klik Si Ceplok untuk ganti tips nutrisi!">
      <div class="ceplok-sprite-wrap" id="ceplok-sprite-wrap"></div>
    </button>
  </div>
  <button type="button" class="ceplok-restore-btn" id="ceplok-restore-btn" hidden title="Buka asisten Si Ceplok">
    <span class="ceplok-mini-icon" id="ceplok-mini-icon"></span>
    <span class="ceplok-restore-text" id="ceplok-restore-text">Si Ceplok</span>
  </button>
</div>
"""

_CSS_MASKOT = """
:host {
  display: block;
  height: 0;
  overflow: visible;
  margin: 0;
  padding: 0;
}

.ceplok-floating {
  position: fixed;
  right: 20px;
  bottom: 18px;
  z-index: 999990;
  font-family: "Courier New", Consolas, monospace;
  user-select: none;
  pointer-events: none;
}

.ceplok-panel {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 8px;
  pointer-events: auto;
}

.ceplok-panel[hidden],
.ceplok-restore-btn[hidden] {
  display: none !important;
}

.ceplok-bubble {
  position: relative;
  width: min(300px, calc(100vw - 44px));
  background: #FFFDF7;
  color: #3E2723;
  border: 3px solid #3E2723;
  box-shadow: 4px 4px 0 #3E2723;
  padding: 10px 12px;
  transition: transform 0.12s steps(2, end);
}

.ceplok-bubble::after {
  content: "";
  position: absolute;
  bottom: -10px;
  right: 34px;
  width: 12px;
  height: 10px;
  background: #FFFDF7;
  border-right: 3px solid #3E2723;
  border-bottom: 3px solid #3E2723;
  transform: rotate(45deg);
}

.ceplok-bubble.pop {
  transform: translateY(-3px);
}

.ceplok-bubble-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
  margin-bottom: 6px;
  padding-bottom: 4px;
  border-bottom: 2px dashed #EFE6D5;
}

.ceplok-badge {
  font-size: 11px;
  font-weight: 700;
  padding: 2px 6px;
  border: 2px solid #3E2723;
  background: #FFE57F;
  color: #3E2723;
  letter-spacing: 0.2px;
}

.ceplok-floating[data-state="happy"] .ceplok-badge {
  background: #B9F6CA;
}

.ceplok-floating[data-state="warning"] .ceplok-badge {
  background: #FFCC80;
}

.ceplok-floating[data-state="hungry"] .ceplok-badge {
  background: #FFAB91;
}

.ceplok-min-btn {
  width: 22px;
  height: 22px;
  line-height: 14px;
  font-family: inherit;
  font-weight: 700;
  font-size: 13px;
  background: #EFE6D5;
  color: #3E2723;
  border: 2px solid #3E2723;
  cursor: pointer;
  padding: 0;
}

.ceplok-min-btn:hover {
  background: #FFB300;
}

.ceplok-msg {
  font-family: system-ui, -apple-system, "Segoe UI", sans-serif;
  font-size: 12.5px;
  line-height: 1.42;
  color: #3E2723;
  font-weight: 500;
}

.ceplok-hint {
  margin-top: 6px;
  font-size: 10.5px;
  color: #795548;
  font-weight: 700;
}

.ceplok-avatar-btn {
  background: transparent;
  border: none;
  padding: 2px;
  margin-right: 6px;
  cursor: pointer;
  pointer-events: auto;
  filter: drop-shadow(3px 3px 0 rgba(62, 39, 35, 0.28));
}

.ceplok-avatar-btn:focus-visible {
  outline: 2px dashed #3E2723;
}

.ceplok-sprite-wrap {
  image-rendering: pixelated;
  transform-origin: center bottom;
}

/* Animasi 4 state ekspresi sesuai spesifikasi */
.ceplok-floating[data-state="idle"] .ceplok-sprite-wrap {
  animation: ceplokBreathing 2.2s steps(2, end) infinite;
}

.ceplok-floating[data-state="happy"] .ceplok-sprite-wrap {
  animation: ceplokHappyBounce 0.75s steps(3, end) infinite alternate;
}

.ceplok-floating[data-state="hungry"] .ceplok-sprite-wrap {
  animation: ceplokHungryDroop 1.8s ease-in-out infinite;
}

.ceplok-floating[data-state="warning"] .ceplok-sprite-wrap {
  animation: ceplokWarningWobble 0.55s steps(2, end) infinite;
}

.ceplok-sprite-wrap.jumping {
  animation: ceplokClickJump 0.36s cubic-bezier(0.22, 1, 0.36, 1) 1 !important;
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
  background: #FFFDF7;
  color: #3E2723;
  border: 3px solid #3E2723;
  box-shadow: 3px 3px 0 #3E2723;
  padding: 5px 10px;
  cursor: pointer;
  font-family: inherit;
  font-size: 12px;
  font-weight: 700;
}

.ceplok-restore-btn:hover {
  background: #FFE57F;
}

.ceplok-mini-icon svg {
  width: 32px;
  height: 32px;
  display: block;
}
"""

_JS_MASKOT = """
const instanceMap = new WeakMap();

export default function(component) {
  const { data, parentElement, setStateValue } = component;
  const root = parentElement.querySelector("#ceplok-floating");
  const panel = parentElement.querySelector("#ceplok-panel");
  const bubble = parentElement.querySelector("#ceplok-bubble");
  const badge = parentElement.querySelector("#ceplok-badge");
  const msg = parentElement.querySelector("#ceplok-msg");
  const spriteWrap = parentElement.querySelector("#ceplok-sprite-wrap");
  const avatarBtn = parentElement.querySelector("#ceplok-avatar-btn");
  const minBtn = parentElement.querySelector("#ceplok-min-btn");
  const restoreBtn = parentElement.querySelector("#ceplok-restore-btn");
  const miniIcon = parentElement.querySelector("#ceplok-mini-icon");
  const restoreText = parentElement.querySelector("#ceplok-restore-text");

  if (!root || !panel || !spriteWrap || !avatarBtn) {
    return () => {};
  }

  let ctx = instanceMap.get(parentElement);
  if (!ctx) {
    ctx = {
      minimized: false,
      tipIndex: 0,
      lastSignature: "",
      blinkTimer: null,
      blinkResetTimer: null,
      waveTimer: null,
      waveToggle: false,
      jumpTimer: null,
    };
    instanceMap.set(parentElement, ctx);
  }

  const state = (data && data.state) || "idle";
  const labelStatus = (data && data.label_status) || "Si Ceplok";
  const pesanUtama = (data && data.pesan_utama) || "Jangan lupa makan bergizi seimbang hari ini ya!";
  const tips = Array.isArray(data && data.daftar_tips) && data.daftar_tips.length > 0
    ? data.daftar_tips
    : [pesanUtama];
  const sprites = (data && data.sprites) || {};
  const miniSprites = (data && data.mini_sprites) || {};

  if (typeof (data && data.minimized) === "boolean" && ctx.lastSignature === "") {
    ctx.minimized = data.minimized;
  }

  root.setAttribute("data-state", state);
  badge.textContent = "Si Ceplok · " + labelStatus;
  restoreText.textContent = labelStatus;

  const signature = state + "::" + pesanUtama;
  if (ctx.lastSignature !== signature) {
    ctx.lastSignature = signature;
    ctx.tipIndex = 0;
    msg.textContent = pesanUtama;
  }

  const renderSpriteFrame = (frameName) => {
    const svgMarkup = sprites[frameName] || sprites[state] || sprites["idle"] || "";
    if (spriteWrap.dataset.frame !== frameName) {
      spriteWrap.innerHTML = svgMarkup;
      spriteWrap.dataset.frame = frameName;
    }
    const miniMarkup = miniSprites[state] || miniSprites["idle"] || "";
    if (miniIcon.dataset.frame !== state) {
      miniIcon.innerHTML = miniMarkup;
      miniIcon.dataset.frame = state;
    }
  };

  if (ctx.blinkTimer) clearInterval(ctx.blinkTimer);
  if (ctx.blinkResetTimer) clearTimeout(ctx.blinkResetTimer);
  if (ctx.waveTimer) clearInterval(ctx.waveTimer);

  renderSpriteFrame(state);

  if (state === "idle") {
    ctx.blinkTimer = setInterval(() => {
      renderSpriteFrame("idle_blink");
      ctx.blinkResetTimer = setTimeout(() => {
        if (root.getAttribute("data-state") === "idle") {
          renderSpriteFrame("idle");
        }
      }, 180);
    }, 3000);
  } else if (state === "happy") {
    ctx.waveTimer = setInterval(() => {
      ctx.waveToggle = !ctx.waveToggle;
      renderSpriteFrame(ctx.waveToggle ? "happy_wave" : "happy");
    }, 450);
  }

  const syncVisibility = () => {
    panel.hidden = ctx.minimized;
    restoreBtn.hidden = !ctx.minimized;
  };
  syncVisibility();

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

  avatarBtn.onclick = () => {
    spriteWrap.classList.remove("jumping");
    void spriteWrap.offsetWidth;
    spriteWrap.classList.add("jumping");
    if (ctx.jumpTimer) clearTimeout(ctx.jumpTimer);
    ctx.jumpTimer = setTimeout(() => {
      spriteWrap.classList.remove("jumping");
    }, 380);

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
    setTimeout(() => bubble.classList.remove("pop"), 150);
  };

  return () => {
    if (ctx.blinkTimer) clearInterval(ctx.blinkTimer);
    if (ctx.blinkResetTimer) clearTimeout(ctx.blinkResetTimer);
    if (ctx.waveTimer) clearInterval(ctx.waveTimer);
    if (ctx.jumpTimer) clearTimeout(ctx.jumpTimer);
  };
}
"""

validasi_sprite_ceplok()
_SPRITE_CACHE = semua_svg_ceplok(ukuran_px=88)
_MINI_SPRITE_CACHE = semua_svg_ceplok(ukuran_px=32)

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
    key: str = "maskot_telur_ceplok",
) -> None:
    """Merender maskot melayang Telur Ceplok beserta speech bubble pengingat nutrisi."""
    state_tersimpan = st.session_state.get(key, {})
    minimized = bool(state_tersimpan.get("minimized", False)) if isinstance(state_tersimpan, dict) else False
    _KOMPONEN_CEPLOK(
        key=key,
        data={
            "state": info_maskot["state"],
            "label_status": info_maskot["label_status"],
            "pesan_utama": info_maskot["pesan_utama"],
            "daftar_tips": info_maskot["daftar_tips"],
            "sprites": _SPRITE_CACHE,
            "mini_sprites": _MINI_SPRITE_CACHE,
            "minimized": minimized,
        },
        on_minimized_change=lambda: None,
    )
