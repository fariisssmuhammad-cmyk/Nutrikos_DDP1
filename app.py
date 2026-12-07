"""Antarmuka NutriKos — Asisten Gizi Anak Kos; logika gizi dan penyimpanan terpisah."""

import os
import base64
from html import escape
from importlib import import_module, reload
from copy import deepcopy
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4

import streamlit as st

accounts = import_module("nutrikos.accounts")
account_ui = import_module("nutrikos.account_ui")

# Server yang sudah terbuka dapat menyimpan modul login sebelum perubahan nama.
# Muat ulang satu kali saat revisinya lama, tanpa mereset sesi atau token pengguna.
if getattr(accounts, "DEMO_IDENTITY_VERSION", None) != 1 or getattr(accounts, "PROFILE_MEDIA_VERSION", None) != 2:
    accounts = reload(accounts)
if getattr(account_ui, "DEMO_IDENTITY_VERSION", None) != 1:
    account_ui = reload(account_ui)

# Streamlit dapat mengganti sys.modules saat hot reload sementara atribut paket
# masih menunjuk modul lama. Ambil modul tema langsung dari cache modul aktif.
sanctuary = import_module("nutrikos.sanctuary")
if getattr(sanctuary, "JOURNAL_GUIDE_VERSION", None) != 10:
    sanctuary = reload(sanctuary)

from nutrikos.balance import (
    analisis_mingguan,
    buat_contoh_mingguan,
    evaluasi_4s5s_harian,
    komponen_entri,
    peta_katalog,
    rentang_mingguan,
    sapaan_waktu_wib,
    status_maskot_ceplok,
)
from nutrikos.charts import (
    grafik_4s5s_mingguan,
    grafik_makro,
    grafik_serat_mingguan,
    grafik_target,
)
from nutrikos.core import (
    TARGET_SERAT_HARIAN,
    buat_entri,
    energi_makro,
    evaluasi_kalori,
    evaluasi_protein,
    hitung_target_harian,
    total_asupan,
    ubah_porsi,
)
from nutrikos.ingredients import build_meal, ingredient_totals, load_ingredients
from nutrikos.mascot import tampilkan_maskot_ceplok
from nutrikos.storage import (
    KesalahanData,
    ekspor_csv,
    ekspor_json,
    muat_katalog,
    muat_pengguna,
    simpan_pengguna,
)
from nutrikos.validation import AKTIVITAS, KOMPONEN_ISI_PIRINGKU, TUJUAN

ROOT = Path(__file__).resolve().parent
DATA_DIR = Path(os.environ.get("NUTRIKOS_DATA_DIR", str(ROOT / "data")))

DAFTAR_HALAMAN: tuple[str, ...] = (
    "Beranda",
    "Profil",
    "Catatan Makanan",
    "Penyeimbang Gizi",
    "Analisis & Riwayat",
)

LABEL_NAVIGASI: dict[str, str] = {
    "Beranda": "🏠  Beranda Dapur",
    "Profil": "👤  Profil & Target Gizi",
    "Catatan Makanan": "🍱  Catatan Makanan",
<<<<<<< HEAD
    "Penyeimbang Gizi": "🥗  Penyeimbang Gizi",
=======
    "Penyeimbang Mingguan & 4S5S": "🥗  Variasi Pangan Mingguan",
>>>>>>> 2f20af02cf332591fead6010a947208c42e33985
    "Analisis & Riwayat": "📊  Analisis & Riwayat",
}

SLUG_FOLDER: dict[str, tuple[str, str]] = {
<<<<<<< HEAD
    halaman_nama: (spec["slug"], spec["tab_label"])
    for halaman_nama, spec in sanctuary.FOLDER_SPECS.items()
=======
    "Profil": ("profil", "📁 Folder 01 · Profil & Kalkulator Gizi"),
    "Catatan Makanan": ("catatan", "📁 Folder 02 · Catatan Makanan & 4S5S"),
    "Penyeimbang Mingguan & 4S5S": ("mingguan", "📁 Folder 03 · Variasi Pangan Mingguan"),
    "Analisis & Riwayat": ("analisis", "📁 Folder 04 · Analisis Visual & Riwayat"),
>>>>>>> 2f20af02cf332591fead6010a947208c42e33985
}

IKON_4S5S: dict[str, str] = {
    "Makanan Pokok": ":material/rice_bowl:",
    "Lauk-Pauk": ":material/egg_alt:",
    "Sayuran": ":material/eco:",
    "Buah-buahan": ":material/nutrition:",
}

def pasang_tema_cozy_kitchen() -> None:
    """Baca aset tema setiap rerun, tanpa bergantung cache modul komponen UI."""
    css = (ROOT / "assets" / "sanctuary.css").read_text(encoding="utf-8")
    background = "linear-gradient(155deg,#F3E5C5 0%,#F5EFE2 48%,#DEC8AB 100%)"
    formats = ((".png", "image/png"), (".jpg", "image/jpeg"),
               (".jpeg", "image/jpeg"), (".webp", "image/webp"))
    candidates = []
    for priority, (extension, mime) in enumerate(formats):
        path = ROOT / "assets" / f"cozy_kitchen_bg{extension}"
        try:
            candidates.append((path.stat().st_mtime_ns, -priority, path, mime))
        except OSError:
            continue
    # Pilih gambar terbaru; jika waktunya sama, ikuti urutan PNG/JPG/JPEG/WebP.
    for _, _, path, mime in sorted(candidates, reverse=True):
        try:
            image = path.read_bytes()
        except OSError:
            continue
        if image:
            encoded = base64.b64encode(image).decode("ascii")
            background = f'url("data:{mime};base64,{encoded}")'
            break
    st.html("<style>" + css.replace("__KITCHEN_BACKGROUND__", background) + "</style>")


def profil_contoh() -> dict[str, Any]:
    """Menyediakan profil fiktif tanpa membaca data pribadi pengguna."""
    profil: dict[str, Any] = {
        "nama": "Mahasiswa Kos",
        "jenis_kelamin": "Pria",
        "usia": 19,
        "berat_kg": 62.0,
        "tinggi_cm": 170.0,
        "tingkat_aktivitas": "Aktivitas Ringan (1.375)",
        "tujuan": "Pertahankan BB",
    }
    profil["target_harian"] = hitung_target_harian(profil)
    return profil


def tandai_perubahan() -> None:
    """Menandai data sesi agar pengguna mengetahui perlunya menyimpan ke JSON."""
    st.session_state["dirty"] = True


def pindah_halaman(tujuan: str) -> None:
    """Mengubah halaman aktif pada state navigasi sidebar sebelum rerun berikutnya."""
    if tujuan in DAFTAR_HALAMAN:
        st.session_state["nav_halaman"] = tujuan


def aktifkan_contoh_dan_catat() -> None:
    """Mengisi profil contoh bila kosong lalu membuka folder Catatan Makanan."""
    data = st.session_state.get("data")
    if isinstance(data, dict) and not data.get("profil"):
        data["profil"] = deepcopy(profil_contoh())
        st.session_state["dirty"] = True
    st.session_state["nav_halaman"] = "Catatan Makanan"


def halaman_beranda(
    data: dict[str, Any],
    katalog: list[dict[str, Any]],
    tanggal: str,
    info_ceplok: dict[str, Any],
    transisi_maskot: str,
    urutan_transisi: int,
    catatan_gabungan=None, jurnal_builder=None, jurnal_tersedia=True,
) -> None:
    """Merender tiga kartu Bento dan empat folder navigasi."""
    sanctuary.home(data, katalog, tanggal, info_ceplok, transisi_maskot, urutan_transisi,
                   DATA_DIR, st.session_state["account"], pindah_halaman,
                   catatan_gabungan, jurnal_builder, jurnal_tersedia)


def panel_status_4s5s(eval_4s5s: dict[str, Any]) -> None:
    """Menampilkan kartu status kelengkapan empat komponen Isi Piringku dan serat harian."""
    st.subheader("Keseimbangan Isi Piringku hari ini")
    kolom = st.columns(len(KOMPONEN_ISI_PIRINGKU))
    for indeks, komp in enumerate(KOMPONEN_ISI_PIRINGKU):
        terpenuhi = eval_4s5s["status_komponen"][komp]
        porsi = eval_4s5s["porsi_komponen"][komp]
        ikon = IKON_4S5S.get(komp, ":material/check_circle:")
        with kolom[indeks].container(border=True):
            st.markdown(f"**{ikon} {komp}**")
            if terpenuhi:
                st.badge(f"Terpenuhi ({porsi:g}x)", icon=":material/check_circle:", color="green")
            else:
                st.badge("Belum ada", icon=":material/schedule:", color="orange")

    rasio_serat = min(eval_4s5s["total_serat_gram"] / TARGET_SERAT_HARIAN, 1.0)
    st.progress(
        rasio_serat,
        text=(
            f"Serat harian: {eval_4s5s['total_serat_gram']:.1f} g / {TARGET_SERAT_HARIAN:.0f} g "
            f"({eval_4s5s['persen_serat']:.0f}%) · Kelengkapan Isi Piringku: {eval_4s5s['jumlah_terpenuhi']}/4 komponen"
        ),
    )


def ringkasan(
    entri: list[dict[str, Any]],
    target: dict[str, float],
    katalog: list[dict[str, Any]] | None = None,
) -> None:
    """Menampilkan angka tercatat, status kalori/protein, dan ringkasan serat harian."""
    total = total_asupan(entri)
    a, b, c, d = st.columns(4)
    a.metric("Kalori tercatat", f'{total["kalori_kkal"]:,.1f} kkal', border=True)
    b.metric("Target model", f'{target["target_kalori"]:,.1f} kkal', border=True)
    selisih = target["target_kalori"] - total["kalori_kkal"]
    c.metric(
        "Sisa kuota kalori" if selisih >= 0 else "Di atas target",
        f"{abs(selisih):,.1f} kkal",
        border=True,
    )
    eval_4s5s = evaluasi_4s5s_harian(entri, katalog)
    d.metric(
        "Skor Isi Piringku & serat",
        f"{eval_4s5s['jumlah_terpenuhi']}/4 komponen",
        f"{eval_4s5s['total_serat_gram']:.1f} g serat",
        border=True,
    )
    rasio = total["kalori_kkal"] / target["target_kalori"]
    st.progress(min(rasio, 1.0), text=f"Kalori tercatat {rasio * 100:.1f}% dari target model")
    if not entri:
        st.info("Belum ada makanan tercatat pada tanggal ini. Tambahkan menu di atas untuk melihat evaluasi gizi.")
        return
    hasil = evaluasi_kalori(total["kalori_kkal"], target["target_kalori"])
    pesan = f'Kategori aturan proyek: **{hasil["status"]}**. {hasil["pesan"]}'
    if hasil["warna"] == "success":
        st.success(pesan, icon=":material/check_circle:")
    elif hasil["warna"] == "warning":
        st.warning(pesan, icon=":material/warning:")
    else:
        st.info(pesan, icon=":material/info:")
    st.caption(
        "Kategori ini hanya membandingkan catatan dengan target perkiraan model. "
        "Catatan bisa belum lengkap; status bukan diagnosis medis."
    )
    saran = evaluasi_protein(total["protein_gram"], target["target_protein_g"])
    if saran:
        st.info("Protein tercatat belum mencapai 75% target model. " + saran, icon=":material/egg_alt:")
    if eval_4s5s["belum_terpenuhi"]:
        st.warning(
            "Komponen Isi Piringku yang masih kosong hari ini: **"
            + ", ".join(eval_4s5s["belum_terpenuhi"])
            + "**.",
            icon=":material/eco:",
        )


def halaman_profil(data: dict[str, Any], user_file: Path | None = None) -> None:
    """Mengumpulkan profil pengguna dan menampilkan hasil estimasi BMR, TDEE, makro, serta serat."""
    st.header("Profil & kalkulator kebutuhan gizi")
    st.caption(
        "Deskripsi aktivitas: sedentari = jarang olahraga; ringan = 1–3x/minggu; "
        "sedang = 3–5x/minggu; sangat aktif = 6–7x/minggu."
    )
    profil = data["profil"] or profil_contoh()
    with st.form("profil_form"):
        nama = st.text_input("Nama panggilan", value=profil["nama"], max_chars=200)
        kiri, kanan = st.columns(2)
        jenis = kiri.selectbox(
            "Jenis kelamin untuk persamaan",
            ["Pria", "Wanita"],
            index=["Pria", "Wanita"].index(profil["jenis_kelamin"]),
        )
        usia = kanan.number_input("Usia (tahun)", 18, 100, int(profil["usia"]), step=1)
        berat = kiri.number_input("Berat badan (kg)", 20.0, 350.0, float(profil["berat_kg"]), step=0.5)
        tinggi = kanan.number_input("Tinggi badan (cm)", 100.0, 250.0, float(profil["tinggi_cm"]), step=0.5)
        aktivitas = st.selectbox(
            "Tingkat aktivitas",
            list(AKTIVITAS),
            index=list(AKTIVITAS).index(profil["tingkat_aktivitas"]),
        )
        tujuan = st.selectbox("Tujuan model", TUJUAN, index=TUJUAN.index(profil["tujuan"]))
        submit = st.form_submit_button("Hitung & gunakan profil", type="primary")
    if submit:
        baru = {
            "nama": nama.strip(),
            "jenis_kelamin": jenis,
            "usia": usia,
            "berat_kg": berat,
            "tinggi_cm": tinggi,
            "tingkat_aktivitas": aktivitas,
            "tujuan": tujuan,
        }
        try:
            baru["target_harian"] = hitung_target_harian(baru)
        except ValueError as exc:
            st.error(str(exc))
        else:
            previous = data["profil"]
            data["profil"] = baru
            if user_file is None:
                tandai_perubahan()
                st.rerun()
            try:
                new_version = simpan_pengguna(data, user_file, st.session_state["versi"])
            except (KesalahanData, ValueError, OSError) as exc:
                data["profil"] = previous
                st.error(f"Profil belum tersimpan: {exc}")
            else:
                st.session_state["versi"] = new_version
                st.session_state["dirty"] = False
                st.rerun()
    if not data["profil"]:
        st.info("Isi formulir lalu klik 'Hitung & gunakan profil', atau tekan 'Coba profil contoh' di sidebar.")
        return
    target = data["profil"]["target_harian"]
    with st.container(key="profile_results_card"):
        st.subheader("Target Energi Harian")
        a, b, c = st.columns(3)
        a.metric("Estimasi energi istirahat (BMR)", f'{target["bmr"]:,.1f} kkal/hari', border=True)
        b.metric("Estimasi energi harian (TDEE)", f'{target["tdee"]:,.1f} kkal/hari', border=True)
        c.metric("Target kalori harian", f'{target["target_kalori"]:,.1f} kkal/hari', border=True)
        st.subheader("Target Makronutrien & Serat")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Target karbohidrat", f'{target["target_karbo_g"]:.1f} g', border=True)
        m2.metric("Target protein", f'{target["target_protein_g"]:.1f} g', border=True)
        m3.metric("Target lemak", f'{target["target_lemak_g"]:.1f} g', border=True)
        m4.metric("Acuan serat harian", f"{TARGET_SERAT_HARIAN:.0f} g", border=True)
        st.caption("Angka ini adalah estimasi model pembelajaran, bukan penilaian kesehatan pribadi.")


def galeri_menu_interaktif(
    data: dict[str, Any],
    katalog: list[dict[str, Any]],
    tanggal: str,
    mingguan: dict[str, Any],
) -> None:
    """Menampilkan kartu menu interaktif sekali klik beserta mode penyeimbang kaya serat."""
    st.subheader("Pilih cepat menu anak kos")
    kiri, kanan = st.columns([2, 1], vertical_alignment="bottom")
    kategori_filter = kiri.segmented_control(
        "Filter komponen menu",
        options=["Rekomendasi Penyeimbang", "Semua", "Sayuran", "Buah-buahan", "Lauk-Pauk", "Makanan Pokok"],
        default="Rekomendasi Penyeimbang" if mingguan["mode_wajib_serat_besok"] else "Semua",
        key="filter_menu_interaktif",
    )
    kunci_serat = kanan.toggle(
        "Mode ketat kaya serat",
        value=bool(mingguan["mode_wajib_serat_besok"]),
        help="Jika aktif, hanya menu kaya serat/seimbang yang dapat dipilih cepat untuk menyeimbangkan gizi minggu ini.",
        key="toggle_mode_ketat_serat",
    )
    if kunci_serat:
        st.info(
            "Mode Penyeimbang Serat aktif: menu tinggi minyak/gorengan, mie instan, dan minuman manis dikunci "
            "sementara pada pilihan cepat agar asupan kembali seimbang sesuai Isi Piringku.",
            icon=":material/eco:",
        )

    id_rekomendasi = {m["id_makanan"] for m in mingguan["menu_penyeimbang_besok"]}
    id_dibatasi = set(mingguan["id_dibatasi_besok"])

    daftar_tampil: list[dict[str, Any]] = []
    for item in katalog:
        komp = komponen_entri(item)
        if kategori_filter == "Rekomendasi Penyeimbang":
            if item["id_makanan"] not in id_rekomendasi:
                continue
        elif kategori_filter and kategori_filter != "Semua":
            if kategori_filter not in komp:
                continue
        daftar_tampil.append(item)

    if not daftar_tampil:
        st.caption("Tidak ada menu pada filter ini. Coba pilih filter 'Semua'.")
        return

    with st.grid(3):
        for item in daftar_tampil[:9]:
            dibatasi = kunci_serat and item["id_makanan"] in id_dibatasi
            direkomendasikan = item["id_makanan"] in id_rekomendasi
            komp_teks = ", ".join(komponen_entri(item)) or "Minuman / Pelengkap"
            serat = float(item.get("serat_gram", 0.0))
            with st.container(border=True):
                st.markdown(f"**{item['nama_makanan']}**")
                if direkomendasikan:
                    st.badge("Penyeimbang kaya serat", icon=":material/eco:", color="green")
                elif item["id_makanan"] in id_dibatasi:
                    st.badge("Kurangi bila berlebih", icon=":material/warning:", color="orange")
                else:
                    st.badge(komp_teks, color="blue")
                st.caption(
                    f"{item['kalori_kkal']:.0f} kkal · P {item['protein_gram']:.1f} g · "
                    f"Serat {serat:.1f} g\n\nKomponen: {komp_teks}"
                )
                if st.button(
                    "Dibatasi mode serat" if dibatasi else "+ Catat 1 porsi",
                    key=f"cepat_{item['id_makanan']}",
                    disabled=dibatasi,
                    width="stretch",
                ):
                    data["riwayat_log"].setdefault(tanggal, []).append(buat_entri(item, 1.0))
                    tandai_perubahan()
                    st.rerun()


<<<<<<< HEAD
@st.cache_data
def katalog_bahan():
    return load_ingredients()


def meal_builder(data, tanggal, user_file):
    catalog = katalog_bahan()
    selected = st.multiselect("Pilih bahan penyusun", options=list(catalog),
                              format_func=lambda key: catalog[key]["nama"])
    if not selected:
        st.caption("Pilih bahan untuk menghitung gizi hidangan berdasarkan beratnya.")
        return
    name = st.text_input("Nama hidangan", max_chars=200, placeholder="Misalnya nasi, tempe, dan bayam")
    weights = {}
    for key in selected:
        weights[key] = st.number_input(f"Berat {catalog[key]['nama']} (g)", min_value=0.1,
                                       value=100.0, step=5.0, key=f"berat_{key}")
    total = ingredient_totals(catalog, weights)
    st.write(f"**{total['kalori_kkal']:.1f} kkal** · Protein {total['protein_gram']:.1f} g · "
             f"Karbohidrat {total['karbo_gram']:.1f} g · Lemak {total['lemak_gram']:.1f} g · "
             f"Serat {total['serat_gram']:.1f} g")
    if st.button("Simpan hidangan ke catatan", type="primary", disabled=not name.strip()):
        entry = build_meal(name, catalog, weights)
        updated = deepcopy(data)
        updated["riwayat_log"].setdefault(tanggal, []).append(entry)
        try:
            version = simpan_pengguna(updated, user_file, st.session_state["versi"])
        except (ValueError, KesalahanData) as exc:
            st.error(str(exc))
        else:
            st.session_state.update(data=updated, versi=version, dirty=False)
            st.toast("Hidangan tersimpan.")
            st.rerun()


def halaman_log(data: dict[str, Any], katalog: list[dict[str, Any]], tanggal: str, user_file: Path) -> None:
    """Menangani tambah, ubah porsi, hapus entri, dan pemantauan Isi Piringku harian."""
    st.header("Catatan makanan & Isi Piringku")
    st.caption(f"Tanggal catatan: {tanggal} · 1 porsi mengacu pada keterangan contoh dalam katalog.")
=======
def halaman_log(data: dict[str, Any], katalog: list[dict[str, Any]], tanggal: str,
                cakupan="tanpa_builder") -> None:
    """Menangani tambah, ubah porsi, hapus entri, dan pemantauan 4 Sehat 5 Sempurna harian."""
    st.header("Catatan makanan")
    st.caption(f"Tanggal catatan: {tanggal}")
>>>>>>> 2f20af02cf332591fead6010a947208c42e33985

    target = data["profil"]["target_harian"]
    mingguan = analisis_mingguan(data["riwayat_log"], tanggal, target, katalog)
    entri = data["riwayat_log"].get(tanggal, [])
    eval_4s5s = evaluasi_4s5s_harian(entri, katalog)

    from nutrikos.meal_builder_ui import (
        tampilkan_meal_builder, tampilkan_catatan_gabungan, tampilkan_kelompok_pangan,
    )

    st.html('<style>\n/* Khusus halaman Catatan Makanan: tidak mengubah tema global. */\n.stApp .st-key-bento_mb_input,\n.stApp .st-key-bento_mb_history,\n.stApp .st-key-bento_mb_summary {\n  box-sizing: border-box; width: 100%; max-width: 1080px;\n  margin: 6px auto 14px !important; padding: 20px !important;\n  border: 1px solid var(--mb-border) !important;\n  border-top: 5px solid var(--mb-accent) !important;\n  border-radius: 18px !important; background: var(--mb-bg) !important;\n  box-shadow: 0 5px 18px rgba(38,70,83,.10) !important;\n  backdrop-filter: none !important;\n}\n.stApp .st-key-bento_mb_input { --mb-bg:#FFF4EC; --mb-border:#D9AA8E; --mb-accent:#B86439; --mb-title:#864528; }\n.stApp .st-key-bento_mb_history { --mb-bg:#EFF5FA; --mb-border:#A5BED4; --mb-accent:#577A9B; --mb-title:#385B79; max-width:920px; }\n.stApp .st-key-bento_mb_summary { --mb-bg:#F1F7EF; --mb-border:#A8C3A1; --mb-accent:#65865C; --mb-title:#45633E; }\n.stApp .st-key-bento_mb_input h3,\n.stApp .st-key-bento_mb_history h3,\n.stApp .st-key-bento_mb_summary h3 { color:var(--mb-title) !important; }\n.stApp .st-key-bento_mb_input [data-testid="stVerticalBlockBorderWrapper"] { border-color:#D9AA8E; }\n.stApp .st-key-mb_search_panel, .stApp .st-key-mb_selection_panel {\n  background:#FFFCF8 !important; border:1px solid #E2C1AB !important;\n  border-radius:13px !important; padding:12px !important;\n}\n.stApp .st-key-bento_mb_input [data-baseweb="tab-list"] { gap:6px; flex-wrap:wrap; }\n.stApp .st-key-bento_mb_input [role="tab"] { border-radius:8px 8px 0 0; padding:8px 12px; }\n.stApp .st-key-bento_mb_input [role="tab"][aria-selected="true"] { background:#F2D9C7; color:#773B23; }\n.stApp .st-key-bento_mb_history [class*="st-key-mb_history_row_"] {\n  background:#FFF !important; border:1px solid #CBD9E5 !important;\n  border-radius:10px !important; padding:9px 12px !important; margin:0 !important;\n}\n.stApp .st-key-bento_mb_history [class*="st-key-mb_history_row_"] [data-testid="stVerticalBlock"] { gap:4px; }\n.stApp .st-key-bento_mb_history .mb-history-meta { display:flex; flex-wrap:wrap; align-items:center; gap:6px; color:#435C70; font-size:.76rem; line-height:1.35; margin:0 0 4px; }\n.stApp .st-key-bento_mb_history .mb-history-food { color:#263E4B; font-size:.91rem; font-weight:550; line-height:1.45; overflow-wrap:anywhere; margin:0; }\n.stApp .st-key-bento_mb_history .mb-source { border-radius:6px; padding:2px 7px; font-weight:650; }\n.stApp .st-key-bento_mb_history .mb-source-builder { background:#F5E0D0; color:#804325; }\n.stApp .st-key-bento_mb_history .mb-source-legacy { background:#E0EAF3; color:#345B7C; }\n.stApp .st-key-bento_mb_history [class*="st-key-mb_history_row_"] button { min-height:2rem; padding:4px 9px; font-size:.78rem; border:1px solid #BCCDDC; border-radius:8px; background:#F5F8FB; color:#385B79; }\n.stApp .st-key-bento_mb_history [class*="st-key-mb_history_row_"] button:hover { background:#E3EDF6; border-color:#577A9B; }\n.stApp .st-key-bento_mb_history [class*="st-key-mb_history_row_"] button:focus-visible { outline:2px solid #385B79; outline-offset:2px; }\n.stApp .st-key-bento_mb_summary .mb-group-chip { display:inline-block; margin:2px 5px 2px 0; padding:5px 10px; border:1px solid #B9CEB3; border-radius:8px; color:#385A32; background:#E2EEDD; font-size:.84rem; }\n@media (max-width:700px) {\n .stApp .st-key-bento_mb_input,.stApp .st-key-bento_mb_history,.stApp .st-key-bento_mb_summary { padding:12px !important; margin-bottom:10px !important; }\n}\n</style>')

<<<<<<< HEAD
    builder, cepat, manual = st.tabs(["Racik dari Bahan", "Katalog Menu Cepat", "Input Manual"])
    with builder:
        meal_builder(data, tanggal, user_file)
    with cepat:
        with st.form("tambah_katalog"):
            pilihan = {
                (
                    f'{m["id_makanan"]} · {m["nama_makanan"]} — {m["kategori"]} '
                    f'({m.get("serat_gram", 0.0):.1f} g serat)'
                ): m
                for m in katalog
            }
            label = st.selectbox("Pilih makanan dari katalog", list(pilihan))
            porsi = st.number_input("Jumlah porsi", min_value=0.1, max_value=100.0, value=1.0, step=0.25)
            ditambah = st.form_submit_button("Tambahkan makanan", type="primary")
        if ditambah:
            data["riwayat_log"].setdefault(tanggal, []).append(buat_entri(pilihan[label], porsi))
            tandai_perubahan()
            st.rerun()

        with st.expander("Pilih cepat dari kartu menu & mode penyeimbang"):
            galeri_menu_interaktif(data, katalog, tanggal, mingguan)

    with manual:
        st.caption("Masukkan gizi per SATU porsi yang kamu definisikan. Gunakan label produk atau sumber yang jelas.")
        with st.form("manual"):
            nama = st.text_input("Nama makanan dan ukuran porsi", max_chars=200)
            k1, k2 = st.columns(2)
            kalori = k1.number_input("Kalori per porsi (kkal)", 0.0, 10000.0, 0.0, step=1.0)
            protein = k2.number_input("Protein per porsi (g)", 0.0, 1000.0, 0.0, step=0.5)
            karbo = k1.number_input("Karbohidrat per porsi (g)", 0.0, 1000.0, 0.0, step=0.5)
            lemak = k2.number_input("Lemak per porsi (g)", 0.0, 1000.0, 0.0, step=0.5)
            serat = k1.number_input("Serat per porsi (g)", 0.0, 200.0, 0.0, step=0.5)
            jumlah = k2.number_input("Porsi makanan manual", 0.1, 100.0, 1.0, step=0.25)
            komponen_manual = st.multiselect(
                "Termasuk komponen Isi Piringku (opsional)",
                options=list(KOMPONEN_ISI_PIRINGKU),
            )
            manual_submit = st.form_submit_button("Tambahkan manual")
        if manual_submit:
            makanan: dict[str, Any] = {
                "id_makanan": "MANUAL-" + uuid4().hex[:12],
                "nama_makanan": nama.strip(),
                "kategori": "Manual",
                "kalori_kkal": kalori,
                "protein_gram": protein,
                "karbo_gram": karbo,
                "lemak_gram": lemak,
                "serat_gram": serat,
                "komponen_isi_piringku": komponen_manual,
            }
            try:
                entri_baru = buat_entri(makanan, jumlah)
            except ValueError as exc:
                st.error(str(exc))
            else:
                data["riwayat_log"].setdefault(tanggal, []).append(entri_baru)
=======
    with st.container(border=True, key="bento_mb_input"):
        st.subheader("01. Catat makanan")
        st.caption("Pilih salah satu cara mencatat makanan.")
        susun, template, manual_tab = st.tabs(["Susun sendiri", "Template menu", "Tambah manual"])
        with susun:
            tampilkan_meal_builder(tanggal)
        with template:
            with st.form("tambah_katalog"):
                pilihan = {
                    (
                        f'{m["id_makanan"]} · {m["nama_makanan"]} — {m["kategori"]} '
                        f'({m.get("serat_gram", 0.0):.1f} g serat)'
                    ): m
                    for m in katalog
                }
                label = st.selectbox("Pilih makanan dari katalog", list(pilihan))
                porsi = st.number_input("Jumlah porsi", min_value=0.1, max_value=100.0, value=1.0, step=0.25)
                ditambah = st.form_submit_button("Tambahkan makanan", type="primary")
            if ditambah:
                data["riwayat_log"].setdefault(tanggal, []).append(buat_entri(pilihan[label], porsi))
>>>>>>> 2f20af02cf332591fead6010a947208c42e33985
                tandai_perubahan()
                st.rerun()

            with st.expander("Pilih cepat dari kartu menu & mode penyeimbang"):
                galeri_menu_interaktif(data, katalog, tanggal, mingguan)
        with manual_tab:
            st.caption("Masukkan gizi per SATU porsi yang kamu definisikan. Gunakan label produk atau sumber yang jelas.")
            with st.form("manual"):
                nama = st.text_input("Nama makanan dan ukuran porsi", max_chars=200)
                k1, k2 = st.columns(2)
                kalori = k1.number_input("Kalori per porsi (kkal)", 0.0, 10000.0, 0.0, step=1.0)
                protein = k2.number_input("Protein per porsi (g)", 0.0, 1000.0, 0.0, step=0.5)
                karbo = k1.number_input("Karbohidrat per porsi (g)", 0.0, 1000.0, 0.0, step=0.5)
                lemak = k2.number_input("Lemak per porsi (g)", 0.0, 1000.0, 0.0, step=0.5)
                serat = k1.number_input("Serat per porsi (g)", 0.0, 200.0, 0.0, step=0.5)
                jumlah = k2.number_input("Porsi makanan manual", 0.1, 100.0, 1.0, step=0.25)
                komponen_manual = st.multiselect(
                    "Termasuk komponen 4 Sehat 5 Sempurna (opsional)",
                    options=list(KOMPONEN_4S5S),
                )
                manual_submit = st.form_submit_button("Tambahkan manual")
            if manual_submit:
                makanan: dict[str, Any] = {
                    "id_makanan": "MANUAL-" + uuid4().hex[:12],
                    "nama_makanan": nama.strip(),
                    "kategori": "Manual",
                    "kalori_kkal": kalori,
                    "protein_gram": protein,
                    "karbo_gram": karbo,
                    "lemak_gram": lemak,
                    "serat_gram": serat,
                    "komponen_4s5s": komponen_manual,
                }
                try:
                    entri_baru = buat_entri(makanan, jumlah)
                except ValueError as exc:
                    st.error(str(exc))
                else:
                    data["riwayat_log"].setdefault(tanggal, []).append(entri_baru)
                    tandai_perubahan()
                    st.rerun()

    with st.container(border=True, key="bento_mb_history"):
        st.subheader("02. Riwayat hari ini")
        def hapus_entri_lama(index, item):
            # Callback berjalan sebelum rerun penuh; hanya hapus baris yang dipilih.
            if 0 <= index < len(entri) and entri[index] is item:
                entri.pop(index)
                tandai_perubahan()

        kelompok = tampilkan_catatan_gabungan(
            entri, katalog, tanggal, hapus_entri_lama=hapus_entri_lama,
        )
        if entri:
            with st.expander("Kelola catatan template atau manual"):
                st.caption("Kelola catatan template atau manual.")
                opsi = {f'{i + 1}. {m["nama_makanan"]} ({m["porsi"]:g} porsi)': i for i, m in enumerate(entri)}
                pilihan_edit = st.selectbox("Entri yang ingin diubah/dihapus", list(opsi))
                index = opsi[pilihan_edit]
                with st.form("edit_entri"):
                    baru = st.number_input(
                        "Porsi baru",
                        0.1,
                        100.0,
                        min(100.0, max(0.1, float(entri[index]["porsi"]))),
                        step=0.25,
                    )
                    b1, b2 = st.columns(2)
                    edit = b1.form_submit_button("Ubah porsi", width="stretch")
                    hapus = b2.form_submit_button("Hapus entri terpilih", width="stretch")
                if edit:
                    entri[index] = ubah_porsi(entri[index], baru)
                if hapus:
                    entri.pop(index)
                if edit or hapus:
                    tandai_perubahan()
                    st.rerun()

    with st.container(border=True, key="bento_mb_summary"):
        st.subheader("03. Ringkasan pangan")
        tampilkan_kelompok_pangan(kelompok)
        st.caption("Kelompok berdasarkan catatan yang tersedia; bukan penilaian kecukupan gizi.")
        if cakupan == "tanpa_builder":
            with st.expander("Informasi sistem lama (belum mencakup Meal Builder)"):
                st.caption("Data Meal Builder belum masuk ke analisis lama. Hasilnya bukan gambaran seluruh asupan.")
                if mingguan["mode_wajib_serat_besok"]:
                    st.warning(
                        f"**Pengingat Penyeimbang Mingguan:** {mingguan['aturan_besok']}",
                        icon=":material/tips_and_updates:",
                    )

                panel_status_4s5s(eval_4s5s)
                ringkasan(entri, target, katalog)


def halaman_penyeimbang_mingguan(
    data: dict[str, Any],
    katalog: list[dict[str, Any]],
    tanggal: str,
) -> None:
    """Menampilkan monitoring konsumsi seminggu terakhir, makanan yang perlu dikurangi, dan menu penyeimbang besok."""
    st.header("Monitoring mingguan & penyeimbang gizi besok")
    target = data["profil"]["target_harian"]
    mingguan = analisis_mingguan(data["riwayat_log"], tanggal, target, katalog)
    tanggal_besok = (date.fromisoformat(tanggal) + timedelta(days=1)).isoformat()

    st.caption(
        f"Rentang evaluasi 7 hari: **{mingguan['tanggal_mulai']}** s.d. **{mingguan['tanggal_akhir']}** · "
        f"Rencana penyeimbang disiapkan untuk besok (**{tanggal_besok}**)."
    )

    with st.container(border=True):
        st.subheader("Ceklis cepat: minggu ini sudah makan apa saja?")
        st.caption(
            "Pilih makanan yang sering kamu makan selama seminggu terakhir (misalnya Ayam Geprek, Mie Instan, "
            "atau Nasi Goreng) agar sistem otomatis mengevaluasi keseimbangan gizi dan menentukan menu besok."
        )
        kiri_aksi, kanan_aksi = st.columns([2, 1], vertical_alignment="bottom")
        with kiri_aksi:
            katalog_map = peta_katalog(katalog)
            opsi_menu = {
                f'{m["nama_makanan"]} ({", ".join(komponen_entri(m)) or "Minuman"})': m["id_makanan"]
                for m in katalog
            }
            pilihan_mingguan = st.multiselect(
                "Pilih menu yang dikonsumsi minggu ini",
                options=list(opsi_menu),
                key="ceklis_menu_mingguan",
            )
        frekuensi_kali = kanan_aksi.number_input(
            "Frekuensi per menu (hari)",
            min_value=1,
            max_value=7,
            value=3,
            step=1,
            key="frek_ceklis_mingguan",
        )
        t1, t2 = st.columns(2)
        if t1.button("Catat ke riwayat minggu ini", type="primary", width="stretch"):
            if not pilihan_mingguan:
                st.warning("Pilih minimal satu menu terlebih dahulu.")
            else:
                daftar_tgl = rentang_mingguan(tanggal, 7)
                for label_menu in pilihan_mingguan:
                    item_katalog = katalog_map[opsi_menu[label_menu]]
                    for urutan in range(int(frekuensi_kali)):
                        tgl_target = daftar_tgl[-(urutan + 1)]
                        data["riwayat_log"].setdefault(tgl_target, []).append(buat_entri(item_katalog, 1.0))
                tandai_perubahan()
                st.rerun()
        if t2.button("Muat contoh minggu anak kos (dominan ayam)", width="stretch"):
            contoh = buat_contoh_mingguan(tanggal, katalog)
            for tgl_contoh, daftar_entri in contoh.items():
                data["riwayat_log"][tgl_contoh] = daftar_entri
            tandai_perubahan()
            st.rerun()

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Skor keseimbangan 7 hari", f"{mingguan['skor_mingguan']:.0f} / 100", border=True)
    m2.metric("Hari tercatat", f"{mingguan['hari_aktif']} / 7 hari", border=True)
    m3.metric(
        "Rata-rata serat harian",
        f"{mingguan['rata_harian']['serat_gram']:.1f} g",
        f"Acuan {TARGET_SERAT_HARIAN:.0f} g",
        border=True,
    )
    m4.metric(
        "Rata-rata kalori harian",
        f"{mingguan['rata_harian']['kalori_kkal']:,.0f} kkal",
        border=True,
    )

    if mingguan["hari_aktif"] == 0:
        st.info(mingguan["aturan_besok"], icon=":material/info:")
        return

    if mingguan["mode_wajib_serat_besok"]:
        st.warning(
            f"**Fokus Besok: {mingguan['fokus_besok']}**\n\n{mingguan['aturan_besok']}",
            icon=":material/eco:",
        )
    else:
        st.success(
            f"**Fokus Besok: {mingguan['fokus_besok']}**\n\n{mingguan['aturan_besok']}",
            icon=":material/check_circle:",
        )

    g1, g2 = st.columns(2)
    grafik_bertema(g1, grafik_4s5s_mingguan(mingguan["hari_4s5s"], mingguan["hari_aktif"]), "Grafik keterpenuhan 4 komponen Isi Piringku dalam 7 hari terakhir")
    grafik_bertema(g2, grafik_serat_mingguan(data["riwayat_log"], mingguan["daftar_tanggal"], katalog), "Grafik asupan serat harian selama 7 hari terakhir")

    kiri_rekap, kanan_kurangi = st.columns([3, 2])
    with kiri_rekap:
        st.subheader("Makanan yang sudah dikonsumsi minggu ini")
        tabel_mingguan = [
            {
                "Menu makanan": item["nama_makanan"],
                "Total porsi": round(item["total_porsi"], 2),
                "Hari makan": f'{item["jumlah_hari"]} hari',
                "Total kalori (kkal)": round(item["total_kalori"], 1),
                "Total serat (g)": round(item["total_serat"], 1),
                "Isi Piringku": ", ".join(item["komponen_4s5s"]) or "Pelengkap",
            }
            for item in mingguan["frekuensi_makanan"]
        ]
        st.dataframe(
            tabel_mingguan,
            hide_index=True,
            width="stretch",
            alt="Tabel frekuensi makanan selama 7 hari terakhir",
        )

    with kanan_kurangi:
        st.subheader("Makanan yang perlu dikurangi")
        if not mingguan["makanan_perlu_dikurangi"]:
            st.success(
                "Belum ada kelompok makanan berlebih yang terdeteksi minggu ini. Pertahankan porsi seimbang!",
                icon=":material/thumb_up:",
            )
        else:
            for temuan in mingguan["makanan_perlu_dikurangi"]:
                with st.container(border=True):
                    st.badge(temuan["kategori_masalah"], icon=":material/warning:", color="orange")
                    st.markdown(f"**Terdeteksi pada:** {temuan['contoh_menu']}")
                    st.caption(f"{temuan['alasan']}\n\n**Saran:** {temuan['saran_pengganti']}")

    st.subheader(f"Rekomendasi menu penyeimbang untuk besok ({tanggal_besok})")
    st.caption(
        "Klik tombol di bawah kartu untuk langsung menjadwalkan menu kaya serat/seimbang ke catatan besok."
    )
    with st.grid(3):
        for rekom in mingguan["menu_penyeimbang_besok"][:6]:
            komp_rekom = ", ".join(komponen_entri(rekom))
            with st.container(border=True):
                st.markdown(f"**{rekom['nama_makanan']}**")
                st.badge(
                    f"{rekom.get('serat_gram', 0.0):.1f} g serat · {komp_rekom}",
                    icon=":material/eco:",
                    color="green",
                )
                st.caption(
                    f"{rekom['kalori_kkal']:.0f} kkal · Protein {rekom['protein_gram']:.1f} g · "
                    f"Lemak {rekom['lemak_gram']:.1f} g"
                )
                if st.button(
                    f"+ Jadwalkan besok ({tanggal_besok})",
                    key=f"besok_{rekom['id_makanan']}",
                    width="stretch",
                ):
                    data["riwayat_log"].setdefault(tanggal_besok, []).append(buat_entri(rekom, 1.0))
                    tandai_perubahan()
                    st.toast(f"{rekom['nama_makanan']} ditambahkan ke jadwal {tanggal_besok}!")
                    st.rerun()


def grafik_bertema(container, figure, description: str) -> None:
    """Presentasi Plotly konsisten dengan kartu krem dan palet NutriKos."""
    figure.update_layout(
        template="plotly_white", paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#264653", family="Arial, sans-serif", size=12),
        title_font=dict(color="#264653", size=16),
        legend=dict(bgcolor="rgba(0,0,0,0)", orientation="h", y=-0.18),
        hoverlabel=dict(bgcolor="#FCFBF7", font_color="#264653"),
    )
    figure.update_xaxes(showgrid=True, gridcolor="#E2DDD0", zeroline=False)
    figure.update_yaxes(showgrid=True, gridcolor="#E2DDD0", zeroline=False)
    with container.container(border=True):
        st.plotly_chart(figure, width="stretch", alt=description, config={"displaylogo": False, "modeBarButtonsToRemove": ["lasso2d", "select2d"]})


def halaman_analisis(
    data: dict[str, Any],
    tanggal: str,
    katalog: list[dict[str, Any]] | None = None,
) -> None:
    """Menampilkan grafik dengan satuan konsisten dan rekap tanggal yang benar-benar dicatat."""
    st.header("Analisis visual & riwayat")
    entri = data["riwayat_log"].get(tanggal, [])
    target = data["profil"]["target_harian"]
    total = total_asupan(entri)
    ringkasan(entri, target, katalog)
    if entri:
        a, b = st.columns(2)
        if sum(energi_makro(total).values()) > 0:
            grafik_bertema(a, grafik_makro(total), "Diagram donat proporsi energi makronutrisi hari ini")
        else:
            a.info("Energi makro masih nol; diagram proporsi belum dapat dibuat.")
        grafik_bertema(b, grafik_target(total, target), "Grafik batang perbandingan gram makronutrisi terhadap target harian")
        st.caption(
            "Diagram donat memakai perkiraan energi 4/4/9, bukan perbandingan gram. "
            "Angkanya dapat berbeda dari kalori pada katalog/label."
        )
    rekap: list[dict[str, Any]] = []
    for hari in sorted(data["riwayat_log"], reverse=True):
        catatan = data["riwayat_log"][hari]
        eval_hari = evaluasi_4s5s_harian(catatan, katalog)
        rekap.append({
            "Tanggal": hari,
            "Jumlah entri": len(catatan),
            "Komponen Isi Piringku": f"{eval_hari['jumlah_terpenuhi']}/4",
            **total_asupan(catatan),
        })
    if rekap:
        st.subheader("Rekap seluruh catatan harian")
        st.dataframe(rekap, hide_index=True, width="stretch", alt="Tabel rekap riwayat harian pengguna")
    else:
        st.info("Riwayat belum tersedia. Hari tanpa catatan tidak diasumsikan sebagai nol konsumsi.")
    st.download_button("Unduh rekap CSV", "\ufeff" + ekspor_csv(data), "nutrikos_rekap.csv", "text/csv")


def info_maskot_awal(jam_wib: int) -> dict[str, Any]:
    """Menyusun pesan sambutan maskot Si Ceplok ketika pengguna belum membuat profil."""
    sapaan = sapaan_waktu_wib(jam_wib)
    pesan = (
        f"{sapaan}! Selamat datang di dapur hangat NutriKos! "
        "Klik 'Coba profil contoh' di sidebar atau buka Folder Profil untuk mulai memantau gizimu ya!"
    )
    return {
        "state": "idle",
        "label_status": "Siap Memasak Gizi!",
        "pesan_utama": pesan,
        "daftar_tips": [
            pesan,
            "Klik 'Coba profil contoh' di sidebar kiri untuk langsung mencoba simulasi NutriKos!",
            "Buka salah satu Folder di bawah untuk mencatat makan harian dan cek Isi Piringku!",
            "NutriKos membantumu menyeimbangkan porsi kalori, protein, serat, dan menu mingguan anak kos.",
        ],
    }


def render_sidebar_progres(data: dict[str, Any], tanggal: str) -> None:
    """Menampilkan kartu progres kalori harian yang rapi di bagian bawah sidebar."""
    entri = data["riwayat_log"].get(tanggal, [])
    total = total_asupan(entri)
    if data["profil"]:
        target_kal = data["profil"]["target_harian"]["target_kalori"]
        persen = min(total["kalori_kkal"] / target_kal * 100.0, 100.0)
        label_kanan = f"{total['kalori_kkal']:,.0f} / {target_kal:,.0f} kkal"
    else:
        persen = 0.0
        label_kanan = "Profil belum aktif"
    st.sidebar.html(
        '<div class="sidebar-progress-card">'
        '<div class="sidebar-progress-top">'
        "<span>🔥 Progres Hari Ini</span>"
        f"<span>{label_kanan}</span>"
        "</div>"
        '<div class="sidebar-progress-track">'
        f'<div class="sidebar-progress-fill" style="width: {persen:.1f}%;"></div>'
        "</div>"
        "</div>"
    )


def main() -> None:
    """Menjalankan NutriKos dengan transisi folder dan maskot Si Ceplok."""
    st.set_page_config(page_title="NutriKos — Asisten Gizi Anak Kos", page_icon="🍳", layout="wide")
    pasang_tema_cozy_kitchen()

    try:
        katalog = muat_katalog(ROOT / "data" / "katalog_makanan.json")
        if "account" not in st.session_state:
            token = st.query_params.get("session")
            if token:
                restored_account = accounts.resolve_session_token(DATA_DIR, token)
                if restored_account:
                    st.session_state["account"] = restored_account
                    st.session_state["session_token"] = token
                else:
                    del st.query_params["session"]
        account = account_ui.gate(DATA_DIR, katalog, profil_contoh)
        token = st.session_state.get("session_token")
        if token and st.query_params.get("session") != token:
            st.query_params["session"] = token
        user_file = accounts.account_dir(DATA_DIR, account) / "nutrition.json"
        if "data" not in st.session_state:
            data_awal, versi = muat_pengguna(user_file)
            st.session_state["data"] = data_awal
            st.session_state["versi"] = versi
            st.session_state["dirty"] = False
    except KesalahanData as exc:
        st.error(str(exc))
        st.info("File asli tidak diubah. Perbaiki file atau pulihkan salinan yang valid lalu muat ulang aplikasi.")
        st.stop()

    data = st.session_state["data"]
    if account.get("demo") and "faris" in data["profil"].get("nama", "").casefold():
        data["profil"]["nama"] = "NUTLOR"
        tandai_perubahan()
    waktu_wib = datetime.now(timezone(timedelta(hours=7)))
    hari_ini = waktu_wib.date()

    # Panel Navigasi Sidebar Modern
    st.sidebar.html(
        '<div class="sidebar-brand-box">'
        '<div class="sidebar-brand-title"><span>🍳</span><span>NutriKos</span></div>'
        '<div class="sidebar-brand-sub">Asisten Gizi Anak Kos · DDP 1</div>'
        "</div>"
    )
    if not data["profil"] and st.sidebar.button("Coba profil contoh", type="primary", width="stretch"):
        data["profil"] = deepcopy(profil_contoh())
        tandai_perubahan()
        st.rerun()

    if st.sidebar.button("Simpan semua perubahan", type="primary", width="stretch"):
        try:
            versi_baru = simpan_pengguna(data, user_file, st.session_state["versi"])
        except (KesalahanData, ValueError) as exc:
            st.sidebar.error(str(exc))
        else:
            st.session_state["versi"] = versi_baru
            st.session_state["dirty"] = False
            st.sidebar.success("Data tersimpan.")

    st.sidebar.caption("JELAJAHI NUTRIKOS")
    halaman = st.session_state.setdefault("nav_halaman", "Beranda")
    if halaman not in DAFTAR_HALAMAN:
        halaman = "Beranda"
        st.session_state["nav_halaman"] = halaman
    for tujuan in DAFTAR_HALAMAN:
        st.sidebar.button(
            LABEL_NAVIGASI.get(tujuan, tujuan), key=f"nav_{DAFTAR_HALAMAN.index(tujuan)}",
            type="primary" if halaman == tujuan else "secondary", width="stretch",
            on_click=pindah_halaman, args=(tujuan,),
        )
    st.sidebar.divider()
    tanggal = st.sidebar.date_input("Tanggal catatan (WIB)", value=hari_ini, key="active_date").isoformat()

    from nutrikos.meal_builder_storage import baca_jurnal
    from nutrikos.meal_builder_integration import (gabungkan, baris_riwayat, cakupan_jurnal, kelompok_periode, status_jurnal)
    try:
        jurnal_builder = baca_jurnal(DATA_DIR, account)
        catatan_gabungan = gabungkan(data["riwayat_log"], katalog, jurnal_builder)
        jurnal_tersedia = True
    except (KesalahanData, ValueError, OSError, KeyError) as exc:
        st.warning(f"Jurnal Meal Builder belum dapat dibaca: {exc}")
        jurnal_builder = []
        catatan_gabungan = gabungkan(data["riwayat_log"], katalog, [])
        jurnal_tersedia = False

    cakupan_mingguan = cakupan_jurnal(jurnal_builder, jurnal_tersedia, tanggal, mingguan=True)
    cakupan_semua = cakupan_jurnal(jurnal_builder, jurnal_tersedia)

    account_ui.header(DATA_DIR, account, data, tanggal, katalog, pindah_halaman)
    if jurnal_builder or not jurnal_tersedia:
        st.sidebar.caption("Jurnal tanggal aktif: " + status_jurnal(catatan_gabungan, tanggal, jurnal_tersedia)["label_status"])
    else:
        render_sidebar_progres(data, tanggal)
    st.sidebar.caption(
        "● Ada perubahan belum disimpan" if st.session_state["dirty"] else "✓ Seluruh perubahan tersimpan"
    )
    st.sidebar.download_button(
        "Cadangkan sesi ke JSON",
        ekspor_json(data),
        "nutrikos_cadangan.json",
        "application/json",
        width="stretch",
    )

    if jurnal_tersedia:
        import json
        st.sidebar.download_button(
            "Unduh cadangan gabungan (JSON)",
            json.dumps({"nutrition": data, "meal_builder_journal": jurnal_builder}, ensure_ascii=False, indent=2, allow_nan=False),
            "nutrikos_cadangan_gabungan.json", "application/json", key="mb_backup_all",
        )

    # Lacak riwayat perpindahan halaman untuk animasi meluncur Si Ceplok
    if "current_page" not in st.session_state:
        st.session_state["current_page"] = halaman
        st.session_state["prev_page"] = halaman
        st.session_state["mascot_transition_seq"] = 0
        transisi_maskot = "none"
    elif st.session_state["current_page"] != halaman:
        sebelumnya = st.session_state["current_page"]
        st.session_state["prev_page"] = sebelumnya
        st.session_state["current_page"] = halaman
        st.session_state["mascot_transition_seq"] = int(st.session_state.get("mascot_transition_seq", 0)) + 1
        if halaman == "Beranda" and sebelumnya != "Beranda":
            transisi_maskot = "to_center"
        elif halaman != "Beranda" and sebelumnya == "Beranda":
            transisi_maskot = "to_corner"
        else:
            transisi_maskot = "none"
    else:
        transisi_maskot = "none"

    urutan_transisi = int(st.session_state.get("mascot_transition_seq", 0))

    # Status jurnal konsisten untuk seluruh metode pencatatan.
    info_ceplok = status_jurnal(catatan_gabungan, tanggal, jurnal_tersedia)

    if halaman == "Beranda":
<<<<<<< HEAD
        with st.container(key="folder-stage--beranda"):
            halaman_beranda(data, katalog, tanggal, info_ceplok, transisi_maskot, urutan_transisi)
            with st.expander("Catatan edukasi & batas model NutriKos"):
                st.caption(
                    "Katalog bawaan berisi data contoh ilustratif untuk simulasi pembelajaran DDP 1 Fasilkom UI, "
                    "belum terverifikasi klinis. Tekan 'Simpan semua perubahan' di sidebar sebelum menutup tab."
                )
    else:
        spec_folder = sanctuary.FOLDER_SPECS[halaman]
        slug = spec_folder["slug"]
        stage_key = f"folder-stage--{spec_folder['stage']}"
        warna_folder = spec_folder["color"]
        label_tab_folder = spec_folder["tab_label"]
        with st.container(key=stage_key, gap=None):
            with st.container(key=f"bungkus_folder_{slug}", gap=None):
                with st.container(
                    key=f"folder_top_bar_{slug}",
                    horizontal=True,
                    horizontal_alignment="distribute",
                    vertical_alignment="bottom",
                    wrap=False,
                    gap="small",
                ):
                    st.markdown(
                        f'<div class="active-folder-ear" style="background:{warna_folder};color:#FFFFFF;'
                        f'border-radius:14px 14px 0 0;padding:8px 20px;font-weight:700;display:inline-flex;'
                        f'align-items:center;gap:8px;"><span>📁</span><span>{escape(label_tab_folder)}</span></div>',
                        unsafe_allow_html=True,
                        width="content",
                    )
                    st.button(
                        "← Ke Beranda",
                        key=f"kembali_beranda_{slug}",
                        on_click=pindah_halaman,
                        args=("Beranda",),
                    )
                with st.container(key=f"isi_folder_{slug}"):
                    if halaman == "Profil":
                        sanctuary.profile_photo_form(DATA_DIR, account)
                        halaman_profil(data, user_file)
                        sanctuary.profile_statistics(DATA_DIR, account, data, katalog)
                    elif not data["profil"]:
                        st.info(
                            "Buat profil terlebih dahulu di Folder Profil, atau tekan 'Coba profil contoh' di sidebar kiri.",
                            icon=":material/person_add:",
                        )
                    elif halaman == "Catatan Makanan":
                        halaman_log(data, katalog, tanggal, user_file)
                    elif halaman == "Penyeimbang Gizi":
                        halaman_penyeimbang_mingguan(data, katalog, tanggal)
                    else:
                        halaman_analisis(data, tanggal, katalog)
                    if halaman == "Catatan Makanan":
                        sanctuary.photo_form(DATA_DIR, account, data, tanggal)
                    elif halaman == "Analisis & Riwayat":
                        sanctuary.gallery(DATA_DIR, account)
=======
        halaman_beranda(data, katalog, tanggal, info_ceplok, transisi_maskot, urutan_transisi,
                         catatan_gabungan, jurnal_builder, jurnal_tersedia)
        with st.expander("Catatan edukasi & batas model NutriKos"):
            st.caption(
                "Katalog bawaan berisi data contoh ilustratif untuk simulasi pembelajaran DDP 1 Fasilkom UI, "
                "belum terverifikasi klinis. Tekan 'Simpan semua perubahan' di sidebar sebelum menutup tab."
            )
    else:
        slug, label_tab_folder = SLUG_FOLDER[halaman]
        with st.container(key=f"bungkus_folder_{slug}"):
            bar_kiri, bar_kanan = st.columns([4, 1], vertical_alignment="bottom")
            bar_kiri.html(f'<div class="active-folder-ear">{label_tab_folder}</div>')
            bar_kanan.button(
                "← Ke Beranda",
                key=f"kembali_beranda_{slug}",
                width="stretch",
                on_click=pindah_halaman,
                args=("Beranda",),
            )
            with st.container(key=f"isi_folder_{slug}"):
                if halaman == "Profil":
                    halaman_profil(data)
                    sanctuary.profile_photo_form(DATA_DIR, account)
                    sanctuary.profile_journal_statistics(DATA_DIR, account, catatan_gabungan, jurnal_tersedia)
                elif halaman == "Catatan Makanan" and not data["profil"]:
                    st.info(
                        "Buat profil terlebih dahulu di Folder Profil, atau tekan 'Coba profil contoh' di sidebar kiri.",
                        icon=":material/person_add:",
                    )
                elif halaman == "Catatan Makanan":
                    halaman_log(data, katalog, tanggal, cakupan_mingguan)
                elif halaman == "Penyeimbang Mingguan & 4S5S":
                    sanctuary.render_weekly_journal(catatan_gabungan, tanggal, jurnal_tersedia)
                else:
                    sanctuary.render_history_journal(catatan_gabungan, tanggal, jurnal_tersedia)
                if halaman == "Catatan Makanan":
                    sanctuary.photo_form(DATA_DIR, account, data, tanggal)
                elif halaman == "Analisis & Riwayat":
                    sanctuary.gallery(DATA_DIR, account)
>>>>>>> 2f20af02cf332591fead6010a947208c42e33985

        # Pada halaman folder, Si Ceplok melayang di pojok kanan bawah (76px)
        tampilkan_maskot_ceplok(
            info_ceplok,
            mode="corner",
            transisi=transisi_maskot,
            urutan_transisi=urutan_transisi,
            pillars=evaluasi_4s5s_harian(data["riwayat_log"].get(tanggal, []), katalog)["jumlah_terpenuhi"],
            streak_days=sanctuary.current_streak(data, tanggal),
        )


if __name__ == "__main__":
    main()
