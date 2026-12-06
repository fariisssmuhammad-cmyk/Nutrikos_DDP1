"""Demo Meal Builder: pencarian pangan dan pilihan sementara, tanpa log utama."""
import base64
from io import BytesIO
from pathlib import Path

import streamlit as st
from PIL import Image, ImageColor

from nutrikos.meal_builder import cari_bahan
from nutrikos.mascot import PALET_PIXEL, SPRITE_CEPLOK

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"


def ikon_ceplok():
    """Gunakan sprite Faris sebagai ikon tab browser."""
    image = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    for y, baris in enumerate(SPRITE_CEPLOK["idle"]):
        for x, kode in enumerate(baris):
            if kode != ".":
                image.putpixel((x, y), ImageColor.getcolor(PALET_PIXEL[kode], "RGBA"))
    return image


st.set_page_config(
    page_title="NutriKos — Meal Builder",
    page_icon=ikon_ceplok(),
    layout="wide",
)


# Pakai aset tema yang sudah ada, tanpa mengedit file CSS milik Faris.
css = (ASSETS / "sanctuary.css").read_text(encoding="utf-8")
gambar = (ASSETS / "cozy_kitchen_bg.jpg").read_bytes()
encoded = base64.b64encode(gambar).decode("ascii")
background = f'url("data:image/jpeg;base64,{encoded}")'
st.html("<style>" + css.replace("__KITCHEN_BACKGROUND__", background) + """
.st-key-bento_meal_header .mb-hero {
    display: flex; align-items: center; gap: 18px; flex-wrap: wrap;
}
.st-key-bento_meal_header .mb-hero img.mb-ceplok {
    flex: 0 0 auto; display: block; width: 112px; height: 112px;
    object-fit: contain; image-rendering: pixelated;
    pointer-events: none; user-select: none;
}
.st-key-bento_meal_header .mb-hero-text { flex: 1 1 220px; min-width: 0; }
.st-key-bento_meal_header .greeting { margin: 6px 0; }
.st-key-bento_meal_search [data-testid="stButton"] button {
    justify-content: flex-start; text-align: left;
    background: #FCFBF7; border: 1px solid #DCE4DE;
}
.st-key-bento_meal_search [data-testid="stButton"] button:hover:not(:disabled) {
    background: #E8EFEA; border-color: #2A9D8F; color: #264653;
}
</style>""")

with st.container(key="bento_meal_header"):
    # Maskot dekoratif biasa, tanpa kontrol fullscreen dari st.image().
    sprite = ikon_ceplok().resize((128, 128), Image.Resampling.NEAREST)
    buffer = BytesIO()
    sprite.save(buffer, format="PNG")
    sprite_base64 = base64.b64encode(buffer.getvalue()).decode("ascii")
    st.html(f"""
        <div class="mb-hero">
            <img class="mb-ceplok" src="data:image/png;base64,{sprite_base64}"
                 alt="Maskot Si Ceplok" width="112" height="112" draggable="false">
            <div class="mb-hero-text">
                <div class="eyebrow">NutriKos Sanctuary · Meal Builder</div>
                <h1 class="greeting">Susun makananmu</h1>
                <p class="muted">Cari dan pilih makanan atau minuman yang ada di piringmu.</p>
            </div>
        </div>
    """)


# Satuan ini hanya pilihan deskriptif, bukan konversi berat referensi.
SATUAN_CONTOH = {
    "BHN-001": ["centong", "mangkuk"],
    "BHN-002": ["potong"],
    "BHN-003": ["potong"],
    "BHN-004": ["buah"],
    "BHN-005": ["potong"],
    "BHN-006": ["buah"],
    "BHN-007": ["gelas", "cangkir"],
}


def pilihan_satuan(bahan):
    satuan = bahan.get("satuan") or SATUAN_CONTOH.get(bahan["id"], ["porsi"])
    satuan = [str(u) for u in satuan]
    ukuran = "mL" if bahan["kategori"].lower() == "minuman" else "gram"
    return list(dict.fromkeys(["Tidak tahu", *satuan, ukuran]))


if "mb_demo_items" not in st.session_state:
    st.session_state.mb_demo_items = []


def tambah_bahan(bahan):
    if not any(item["id"] == bahan["id"] for item in st.session_state.mb_demo_items):
        st.session_state.mb_demo_items.append(bahan)
    # Callback berjalan sebelum widget dibuat kembali, sehingga input dapat direset.
    st.session_state.mb_demo_query = ""


def hapus_bahan(id_bahan):
    for key in (f"mb_unit_{id_bahan}", f"mb_amount_{id_bahan}"):
        st.session_state.pop(key, None)
    st.session_state.mb_demo_items = [
        item for item in st.session_state.mb_demo_items if item["id"] != id_bahan
    ]


def kosongkan():
    for bahan in st.session_state.mb_demo_items:
        for key in (f'mb_unit_{bahan["id"]}', f'mb_amount_{bahan["id"]}'):
            st.session_state.pop(key, None)
    st.session_state.mb_demo_items = []
    st.session_state.mb_demo_query = ""


@st.fragment
def tampilkan_meal_builder():
    """Pencarian live hanya memperbarui bagian demo ini, bukan seluruh halaman."""
    kiri, kanan = st.columns([1.2, 1], gap="medium")
    with kiri:
        with st.container(key="bento_meal_search"):
            st.subheader("Cari bahan pangan")
            query = st.text_input(
                "Cari makanan atau minuman",
                type="search",
                live=True,
                placeholder="Contoh: nasi, ayam, tempe...",
                label_visibility="collapsed",
                key="mb_demo_query",
            )
            if query and query.strip():
                hasil = cari_bahan(query)
                if hasil:
                    for bahan in hasil[:8]:
                        sudah = any(item["id"] == bahan["id"] for item in st.session_state.mb_demo_items)
                        st.button(
                            f'{"✓" if sudah else "+"}  {bahan["nama"]} · {bahan["kategori"]}',
                            key=f'mb_add_{bahan["id"]}',
                            on_click=tambah_bahan,
                            args=(bahan,),
                            disabled=sudah,
                            width="stretch",
                        )
                    if len(hasil) > 8:
                        st.caption("Ketik lebih spesifik untuk melihat hasil lainnya.")
                else:
                    st.caption("Belum ditemukan. Coba kata pencarian lain.")
            else:
                st.caption("Ketik nama makanan. Saran akan muncul secara otomatis.")

    with kanan:
        with st.container(key="bento_meal_selection"):
            st.subheader("Isi makananmu")
            if not st.session_state.mb_demo_items:
                st.caption("Pilihanmu masih kosong. Cari makanan untuk menambahkannya.")
            for bahan in st.session_state.mb_demo_items:
                id_bahan = bahan["id"]
                nama, aksi = st.columns([3, 1.4], vertical_alignment="center")
                with nama:
                    st.text(bahan["nama"])
                    st.caption(bahan["kategori"])
                with aksi:
                    st.button(
                        "Hapus", key=f"mb_remove_{id_bahan}",
                        on_click=hapus_bahan, args=(id_bahan,), width="stretch",
                    )
                satuan, jumlah = st.columns([1, 1])
                with satuan:
                    unit = st.selectbox(
                        "Satuan (opsional)", pilihan_satuan(bahan),
                        key=f"mb_unit_{id_bahan}",
                    )
                with jumlah:
                    if unit != "Tidak tahu":
                        st.text_input(
                            "Jumlah (opsional)", placeholder="Jika diketahui",
                            key=f"mb_amount_{id_bahan}",
                        )
                    else:
                        st.caption("Boleh dicatat tanpa takaran.")
                st.divider()
            st.button("Kosongkan pilihan", on_click=kosongkan,
                      disabled=not st.session_state.mb_demo_items, width="stretch")
            st.caption("Takaran hanya catatan opsional. Tidak perlu menimbang makanan.")
            st.caption("Mode demo · Belum disimpan ke catatan utama atau digunakan dalam perhitungan.")


tampilkan_meal_builder()
