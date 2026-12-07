"""Meal Builder ringkas dan tampilan catatan gabungan (tanpa mengubah log gizi)."""
import os
from html import escape
from pathlib import Path

import streamlit as st
from nutrikos.balance import komponen_entri, peta_katalog
from nutrikos.meal_builder import cari_bahan
from nutrikos.meal_builder_gizi import catatan_kehati_hatian, hitung_gizi_catatan, teks_ringkas
from nutrikos.meal_builder_storage import (
    WAKTU_MAKAN, baca_jurnal, simpan_catatan, hapus_catatan,
)

DATA_DIR = Path(os.environ.get("NUTRIKOS_DATA_DIR", str(Path(__file__).resolve().parent.parent / "data")))

# Pemetaan untuk menampilkan kelompok pangan, bukan menghitung skor.
KELOMPOK = {
    "Makanan Pokok": "Makanan pokok",
    "Makanan pokok": "Makanan pokok",
    "Lauk Pauk": "Lauk pauk",
    "Lauk hewani": "Lauk pauk",
    "Lauk nabati": "Lauk pauk",
    "Sayur-mayur": "Sayuran",
    "Sayuran": "Sayuran",
    "Buah-buahan": "Buah-buahan",
    "Susu": "Susu",
    "Minuman": "Minuman",
}


def susun_riwayat(entri, katalog, catatan, tanggal):
    """Buat daftar untuk tampilan saja; tidak menulis atau mengubah data asal."""
    hasil = []
    katalog_map = peta_katalog(katalog)
    for index, item in enumerate(entri):
        hasil.append({
            "index_lama": index,
            "asal": "Manual" if item.get("id_makanan", "").startswith("MANUAL-") else "Katalog",
            "waktu": "Waktu makan tidak dicatat",
            "id_jurnal": None,
            "komponen": [{
                "nama": item["nama_makanan"],
                "takaran": None,
                "kelompok": [KELOMPOK.get(k, k) for k in komponen_entri(item, katalog_map)],
            }],
        })
    for c in catatan:
        if c["tanggal"] != tanggal:
            continue
        hasil.append({
            "asal": "Meal Builder",
            "waktu": c["waktu"],
            "id_jurnal": c["id"],
            "gizi": hitung_gizi_catatan(c["komponen"]),
            "komponen": [{
                "nama": b["nama"],
                "takaran": b.get("takaran"),
                "kelompok": [KELOMPOK.get(b["kategori"], b["kategori"])],
            } for b in c["komponen"]],
        })
    return hasil


@st.fragment
def tampilkan_meal_builder(tanggal):
    """Pencarian langsung dan draf terpisah per akun serta tanggal."""
    akun = st.session_state.get("account")
    if not akun or not akun.get("id"):
        st.info("Masuk ke akun untuk menggunakan Meal Builder.")
        return
    prefix = f"mb_{akun['id']}_{tanggal}_"
    k_items = prefix + "items"
    k_query = prefix + "query"
    if k_items not in st.session_state:
        st.session_state[k_items] = []

    def tambah(bahan):
        if not any(b["id"] == bahan["id"] for b in st.session_state[k_items]):
            st.session_state[k_items].append(bahan)
        st.session_state[k_query] = ""

    def hapus(ident):
        st.session_state[k_items] = [b for b in st.session_state[k_items] if b["id"] != ident]
        for suffix in ("unit_", "amount_"):
            st.session_state.pop(prefix + suffix + ident, None)

    def kosongkan():
        for b in list(st.session_state[k_items]):
            hapus(b["id"])
        st.session_state[k_query] = ""

    def simpan():
        items = []
        for b in st.session_state[k_items]:
            ident = b["id"]
            unit = st.session_state.get(prefix + "unit_" + ident, "Tidak tahu")
            jumlah = st.session_state.get(prefix + "amount_" + ident, "").strip()
            takaran = f"{jumlah} {unit}" if jumlah and unit != "Tidak tahu" else None
            items.append({**b, "takaran": takaran})
        try:
            simpan_catatan(DATA_DIR, akun, tanggal, st.session_state[prefix + "waktu"], items)
        except (ValueError, OSError, KeyError) as exc:
            st.session_state[prefix + "error"] = f"Gagal menyimpan: {exc}"
        else:
            kosongkan()
            st.session_state[prefix + "success"] = "Catatan berhasil disimpan."
            st.session_state[prefix + "refresh_app"] = True

    # Fragment search biasanya hanya rerun sebagian halaman. Setelah simpan,
    # rerun seluruh app agar riwayat gabungan di luar fragment ikut diperbarui.
    if st.session_state.pop(prefix + "refresh_app", False):
        st.rerun()

    with st.container():
        with st.container(border=True, key="mb_search_panel"):
            st.markdown("**Cari bahan pangan**")
            st.caption("Cari makanan atau minuman, lalu susun catatanmu.")
            query = st.text_input(
                "Cari makanan atau minuman", type="search", live=True,
                placeholder="Contoh: nasi, ayam, tempe...",
                label_visibility="collapsed", key=k_query,
            )
            if query and query.strip():
                hasil = cari_bahan(query)
                for b in hasil[:8]:
                    sudah = any(x["id"] == b["id"] for x in st.session_state[k_items])
                    st.button(f'{"✓" if sudah else "+"}  {b["nama"]} · {b["kategori"]}',
                              key=prefix + "add_" + b["id"], on_click=tambah,
                              args=(b,), disabled=sudah, width="stretch")
                if not hasil:
                    st.caption("Belum ditemukan. Coba kata pencarian lain.")
                elif len(hasil) > 8:
                    st.caption("Ketik lebih spesifik untuk hasil lainnya.")
            else:
                st.caption("Saran muncul otomatis ketika kamu mengetik.")

        with st.container(border=True, key="mb_selection_panel"):
            st.subheader("Isi makananmu")
            if not st.session_state[k_items]:
                st.caption("Belum ada komponen yang dipilih.")
            for b in st.session_state[k_items]:
                ident = b["id"]
                with st.container(border=True):
                    nama, aksi = st.columns([4, 1], vertical_alignment="center")
                    with nama:
                        st.text(b["nama"])
                        st.caption(b["kategori"])
                    with aksi:
                        st.button("Hapus", key=prefix + "remove_" + ident,
                                  on_click=hapus, args=(ident,), width="stretch")
                    pilihan = list(dict.fromkeys(["Tidak tahu", "gram", *(b.get("satuan") or ["porsi"])]))
                    col_unit, col_amount = st.columns(2)
                    with col_unit:
                        unit = st.selectbox("Satuan (opsional)", pilihan, key=prefix + "unit_" + ident)
                    with col_amount:
                        if unit != "Tidak tahu":
                            st.text_input("Jumlah (opsional)", placeholder="Jika diketahui",
                                          key=prefix + "amount_" + ident, max_chars=60)
                        else:
                            st.caption("Boleh dicatat tanpa takaran.")
            if st.session_state[k_items]:
                draf = []
                for b in st.session_state[k_items]:
                    unit = st.session_state.get(prefix + "unit_" + b["id"], "Tidak tahu")
                    jumlah = (st.session_state.get(prefix + "amount_" + b["id"]) or "").strip()
                    draf.append({"id": b["id"], "nama": b["nama"],
                                 "takaran": f"{jumlah} {unit}" if jumlah and unit != "Tidak tahu" else None})
                hasil_gizi = hitung_gizi_catatan(draf)
                st.markdown("**Perkiraan gizi catatan ini**")
                st.info(teks_ringkas(hasil_gizi))
                if hasil_gizi["dihitung"]:
                    for pesan in catatan_kehati_hatian(hasil_gizi):
                        st.caption(pesan)
            st.selectbox("Waktu makan", WAKTU_MAKAN, key=prefix + "waktu")
            simpan_col, kosong_col = st.columns([2, 1])
            with simpan_col:
                st.button("Simpan catatan", type="primary", on_click=simpan,
                          key=prefix + "save", disabled=not st.session_state[k_items], width="stretch")
            with kosong_col:
                st.button("Kosongkan pilihan", on_click=kosongkan, key=prefix + "clear",
                          disabled=not st.session_state[k_items], width="stretch")
            if pesan := st.session_state.pop(prefix + "success", None):
                st.success(pesan)
            if pesan := st.session_state.pop(prefix + "error", None):
                st.error(pesan)
            st.caption("Catatan muncul pada riwayat gabungan di bawah. Takaran bersifat opsional.")


def tampilkan_catatan_gabungan(entri, katalog, tanggal, hapus_entri_lama=None):
    """Satu daftar tampilan dari dua penyimpanan; tidak menggabungkan angka gizi."""
    akun = st.session_state.get("account")
    if not akun or not akun.get("id"):
        return set()
    prefix = f"mb_history_{akun['id']}_{tanggal}_"

    def hapus_jurnal(ident):
        try:
            hapus_catatan(DATA_DIR, akun, ident)
        except (ValueError, OSError, KeyError) as exc:
            st.session_state[prefix + "error"] = f"Gagal menghapus: {exc}"

    st.caption(tanggal)
    if pesan := st.session_state.pop(prefix + "error", None):
        st.error(pesan)
    try:
        catatan = baca_jurnal(DATA_DIR, akun)
    except (ValueError, OSError, KeyError) as exc:
        st.error(f"Jurnal Meal Builder tidak dapat dibaca: {exc}")
        catatan = []
    riwayat = susun_riwayat(entri, katalog, catatan, tanggal)
    kelompok = set()
    if not riwayat:
        st.caption("Belum ada catatan yang dapat ditampilkan untuk tanggal ini.")
    for i, r in enumerate(riwayat):
        for b in r["komponen"]:
            kelompok.update(b["kelompok"])
        isi = " • ".join(
            escape(b["nama"] + (" · " + b["takaran"] if b["takaran"] else ""))
            for b in r["komponen"]
        )
        sumber = "builder" if r["id_jurnal"] else "legacy"
        teks = (
            '<div class="mb-history-meta"><span>' + escape(r["waktu"]) + '</span>'
            + '<span class="mb-source mb-source-' + sumber + '">'
            + escape(r["asal"]) + '</span></div>'
            + '<div class="mb-history-food">' + isi + '</div>'
            + ('<div style="font-size:.8rem;color:#385B79;margin-top:3px">'
               + escape(teks_ringkas(r["gizi"])) + '</div>' if r.get("gizi") else '')
        )
        with st.container(border=True, key=f"mb_history_row_{i}"):
            if r["id_jurnal"]:
                info, aksi = st.columns([5, 1], vertical_alignment="center")
                with info:
                    st.html(teks)
                with aksi:
                    st.button("Hapus", key=prefix + r["id_jurnal"],
                              help="Hapus catatan Meal Builder ini",
                              on_click=hapus_jurnal, args=(r["id_jurnal"],))
            elif hapus_entri_lama is not None:
                index = r["index_lama"]
                info, aksi = st.columns([5, 1], vertical_alignment="center")
                with info:
                    st.html(teks)
                with aksi:
                    st.button("Hapus", key=prefix + f"legacy_{index}",
                              help="Hapus catatan ini; simpan perubahan melalui sidebar.",
                              on_click=hapus_entri_lama, args=(index, entri[index]))
            else:
                st.html(teks)
    total_builder = sum(r["gizi"]["total"]["kalori_kkal"] for r in riwayat if r.get("gizi"))
    if total_builder:
        st.caption(f"Total perkiraan kalori Meal Builder tanggal ini: ≈ {total_builder:.0f} kkal "
                   "(belum digabung ke progres kalori harian di dashboard).")
    if entri and hapus_entri_lama is not None:
        st.caption("Perubahan katalog/manual disimpan permanen lewat Simpan semua perubahan di sidebar.")
    st.caption("Daftar ini menggabungkan catatan menu lama dan Meal Builder untuk tanggal terpilih. "
               "Analisis gizi lama belum mencakup jurnal Meal Builder; tidak menggambarkan seluruh asupan.")
    return kelompok


def tampilkan_kelompok_pangan(kelompok):
    """Ringkasan deskriptif, tanpa skor atau penilaian makanan."""
    if not kelompok:
        st.caption("Belum ada kelompok pangan yang tercatat.")
        return
    st.markdown("**Kelompok pangan tercatat**")
    st.html("".join(
        '<span class="mb-group-chip">' + escape(k) + "</span>"
        for k in sorted(kelompok)
    ))
