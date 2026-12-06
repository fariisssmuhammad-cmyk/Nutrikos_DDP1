"""Sinkronisasi tampilan jurnal gabungan. Tidak mengubah data pengguna."""
import ast
import hashlib
from pathlib import Path
import tempfile

CHANGES = {'app.py': ('2b9e73fb6ccf8dbe9a6a5d8c011617df26ea1bcb5ed351a7f982240e9a76e308',
            [(510,
              511,
              '            st.caption("Data komposisi pangan belum lengkap; ringkasan ini menggunakan '
              'kelompok tercatat.")\n'),
             (858,
              859,
              '    from nutrikos.meal_builder_integration import (gabungkan, baris_riwayat, cakupan_jurnal, '
              'kelompok_periode, status_jurnal)\n'),
             (874,
              875,
              '        st.sidebar.caption("Jurnal tanggal aktif: " + status_jurnal(catatan_gabungan, '
              'tanggal, jurnal_tersedia)["label_status"])\n'),
             (918,
              920,
              '    # Status gabungan tidak menilai kondisi tubuh dari catatan yang belum lengkap.\n'
              '    if jurnal_builder or not jurnal_tersedia:\n'
              '        info_ceplok = status_jurnal(catatan_gabungan, tanggal, jurnal_tersedia)\n'
              '    elif data["profil"]:\n'),
             (962,
              963,
              '                    if jurnal_builder or not jurnal_tersedia:\n'
              '                        sanctuary.profile_journal_statistics(DATA_DIR, account, '
              'catatan_gabungan, jurnal_tersedia)\n'
              '                    else:\n'
              '                        sanctuary.profile_statistics(DATA_DIR, account, data, katalog)\n'),
             (982,
              983,
              '                            sanctuary.render_journal_summary(catatan_gabungan, tanggal, '
              'jurnal_tersedia)\n'),
             (997,
              998,
              '                        sanctuary.render_journal_summary(catatan_gabungan, '
              'tersedia=jurnal_tersedia)\n'),
             (1005,
              1006,
              '            info_ceplok if jurnal_builder or not jurnal_tersedia else '
              'sanctuary.home_mascot_info(\n')]),
 'nutrikos/sanctuary.py': ('1318f2bb43e1732572db68e1d4a567c9017c107364ffb726ab80a00bbac70ff9',
                           [(614,
                             616,
                             '    gabungan_aktif = bool(jurnal_builder) or not jurnal_tersedia\n'
                             '    catatan_gabungan = catatan_gabungan or {}\n'),
                            (628,
                             643,
                             '        if gabungan_aktif:\n'
                             '            tampilkan_maskot_ceplok(info, mode="hero", transisi=transition, '
                             'urutan_transisi=sequence)\n'
                             '            hari = catatan_gabungan.get(day, {})\n'
                             '            st.markdown("**Catatan tanggal terpilih**")\n'
                             '            st.text(" · ".join(hari.get("nama", [])) or "Belum ada catatan '
                             'yang dapat ditampilkan.")\n'
                             '            st.caption("Kelompok tercatat: " + (" · '
                             '".join(hari.get("kelompok", [])) or "Belum diketahui"))\n'
                             '            st.button("Buka jurnal", key="ceplok_buka_jurnal", '
                             'on_click=navigate, args=("Catatan Makanan",), width="stretch")\n'
                             '            journal_assistant_widgets(day, catalog)\n'
                             '        else:\n'
                             '            tampilkan_maskot_ceplok(home_mascot_info(info, day, '
                             'data["riwayat_log"].get(day, []), total["kalori_kkal"],\n'
                             '                                                        '
                             'data["profil"].get("target_harian", {}).get("target_kalori"), '
                             'evaluation["jumlah_terpenuhi"]), mode="hero", transisi=transition, '
                             'urutan_transisi=sequence)\n'
                             '            target = data["profil"].get("target_harian", '
                             '{}).get("target_kalori", 0)\n'
                             '            for label, current, maximum, color, unit in (\n'
                             '                ("Kalori", total["kalori_kkal"], target, "#F4A261", "kkal"),\n'
                             '                ("Serat", evaluation["total_serat_gram"], '
                             'evaluation["target_serat_gram"], "#8AB17D", "g"),\n'
                             '                ("Kelengkapan 4S5S", evaluation["jumlah_terpenuhi"], 5, '
                             '"#2A9D8F", "komponen"),\n'
                             '            ):\n'
                             '                percent = min(100, current / maximum * 100) if maximum else 0\n'
                             "                st.html(f'<div "
                             'class="progress-label"><span>{label}</span><span>{current:,.0f} / '
                             "{maximum:,.0f} {unit}</span></div>'\n"
                             '                        f\'<div class="progress-track" role="progressbar" '
                             'aria-label="{label}" aria-valuenow="{percent:.0f}" aria-valuemin="0" '
                             'aria-valuemax="100">\'\n'
                             '                        f\'<div class="progress-fill" '
                             'style="width:{percent}%;background:{color}"></div></div>\')\n'
                             '            if not target:\n'
                             '                st.caption("Lengkapi profil untuk menampilkan target '
                             'harian.")\n'
                             '            assistant_widgets(data, catalog, day, total, evaluation)\n'),
                            (651,
                             654,
                             '    if gabungan_aktif:\n'
                             '        with st.container(key="nutrition_guide", gap="small"):\n'
                             '            st.markdown("**Ringkasan jurnal pangan**")\n'
                             '            render_journal_summary(catatan_gabungan, day, jurnal_tersedia)\n'
                             '    else:\n'
                             '        nutrition_guide(data, catalog, day, total, evaluation)\n'),
                            (662,
                             662,
                             '\n'
                             '\n'
                             'def journal_assistant_widgets(day, catalog):\n'
                             '    """Pertahankan akses hidrasi dan ide menu tanpa penilaian asupan."""\n'
                             '    glasses = st.session_state.get("hydration_by_date", {}).get(day, 0)\n'
                             '    with st.container(key="hydration_widget", gap="small"):\n'
                             '        st.caption(f"Catatan minum: {glasses} gelas")\n'
                             '        plus, reset = st.columns([2, 1], gap="small")\n'
                             '        plus.button("+1 Gelas", key="hydration_add", '
                             'on_click=update_hydration, args=(day,), width="stretch")\n'
                             '        reset.button("Reset", key="hydration_reset", '
                             'on_click=update_hydration, args=(day, True), width="stretch")\n'
                             '    menu, greet = st.columns(2, gap="small")\n'
                             '    menu.button("🎲 Ide Menu Kos", key="ceplok_journal_menu", width="stretch")\n'
                             '    greet.button("💬 Sapa Si Ceplok", key="ceplok_journal_greet", '
                             'width="stretch")\n'
                             '    if st.session_state.get("ceplok_journal_menu") and catalog:\n'
                             '        st.text("Ide menu: " + random.choice(catalog)["nama_makanan"])\n'
                             '    if st.session_state.get("ceplok_journal_greet"):\n'
                             '        st.caption("Halo! Semoga harimu menyenangkan.")\n'
                             '\n'
                             '\n'
                             'def render_journal_summary(gabungan, tanggal=None, tersedia=True):\n'
                             '    from nutrikos.meal_builder_integration import statistik_jurnal\n'
                             '    stats = statistik_jurnal(gabungan, tanggal)\n'
                             '    cols = st.columns(2)\n'
                             '    cols[0].metric("Tanggal dengan catatan", stats["hari"])\n'
                             '    cols[1].metric("Nama pangan berbeda", len(stats["nama"]))\n'
                             '    st.text("Kelompok tercatat: " + (" · ".join(stats["kelompok"]) or "Belum '
                             'diketahui"))\n'
                             '    st.caption("Sumber: " + (" · ".join(stats["sumber"]) or "Belum ada '
                             'catatan"))\n'
                             '    st.caption("Ringkasan deskriptif; komposisi gizi gabungan belum tersedia." '
                             'if tersedia else "Sebagian jurnal belum dapat dibaca; ringkasan sementara.")\n'
                             '\n'
                             '\n'
                             'def profile_journal_statistics(root, account, gabungan, tersedia=True):\n'
                             '    from nutrikos.meal_builder_integration import baris_riwayat\n'
                             '    st.subheader("Kartu Warga Kos & Statistik Jurnal")\n'
                             '    with st.container(key="journey_banner"):\n'
                             '        badge(root, account)\n'
                             '        st.caption("Ringkasan catatan dari katalog, manual, dan Meal '
                             'Builder.")\n'
                             '    render_journal_summary(gabungan, tersedia=tersedia)\n'
                             '    st.caption(f"Momen foto kuliner: {len(accounts.journal(root, account))} '
                             'foto")\n'
                             '    with st.expander("Riwayat makanan yang tercatat"):\n'
                             '        rows = baris_riwayat(gabungan)\n'
                             '        if rows:\n'
                             '            st.dataframe(rows, hide_index=True, width="stretch")\n'
                             '        else:\n'
                             '            st.caption("Belum ada riwayat yang dapat ditampilkan.")\n')]),
 'nutrikos/meal_builder_integration.py': ('b7b3fda2799c2048d3611e03184014bd0b6ca1736cd933676387a48996dfd4e8',
                                          [(66,
                                            66,
                                            '\n'
                                            '\n'
                                            'def statistik_jurnal(gabungan, tanggal=None):\n'
                                            '    """Ringkasan deskriptif dari tanggal dan nama yang '
                                            'tercatat, bukan jumlah asupan."""\n'
                                            '    from nutrikos.balance import rentang_mingguan\n'
                                            '    periode = set(rentang_mingguan(tanggal)) if tanggal else '
                                            'None\n'
                                            '    baris = [v for d, v in gabungan.items() if (periode is None '
                                            'or d in periode) and v.get("nama")]\n'
                                            '    return {\n'
                                            '        "hari": len(baris),\n'
                                            '        "nama": sorted({n for v in baris for n in v["nama"]}, '
                                            'key=str.casefold),\n'
                                            '        "kelompok": sorted({k for v in baris for k in '
                                            'v.get("kelompok", [])}),\n'
                                            '        "sumber": sorted({k for v in baris for k in '
                                            'v.get("sumber", [])}),\n'
                                            '    }\n'
                                            '\n'
                                            '\n'
                                            'def status_jurnal(gabungan, tanggal, tersedia=True):\n'
                                            '    """Status pencatatan tidak menyimpulkan lapar, kenyang, '
                                            'atau kesehatan."""\n'
                                            '    if not tersedia:\n'
                                            '        label, pesan = "Jurnal belum lengkap", "Sebagian '
                                            'catatan belum bisa dibaca."\n'
                                            '    elif gabungan.get(tanggal, {}).get("nama"):\n'
                                            '        label, pesan = "Ada catatan makanan", "Catatan tanggal '
                                            'ini tersedia di jurnalmu."\n'
                                            '    else:\n'
                                            '        label, pesan = "Belum ada catatan", "Kamu bisa membuka '
                                            'jurnal kapan saja."\n'
                                            '    return {"state": "idle", "label_status": label, '
                                            '"pesan_utama": pesan, "daftar_tips": [pesan]}\n')])}

def main():
    root = Path(__file__).resolve().parent
    originals = {}
    outputs = {}
    for name, (expected, changes) in CHANGES.items():
        path = root / name
        try:
            old = path.read_text(encoding="utf-8-sig")
        except OSError as exc:
            print("PATCH GAGAL:", exc)
            return 1
        if hashlib.sha256(old.encode("utf-8")).hexdigest() != expected:
            print("PATCH GAGAL: versi berbeda atau sudah diterapkan:", name)
            print("Tidak ada file diubah.")
            return 1
        lines = old.splitlines(keepends=True)
        for start, end, replacement in reversed(changes):
            lines[start:end] = [replacement]
        result = "".join(lines)
        ast.parse(result, filename=name)
        originals[path] = path.read_bytes()
        outputs[path] = result

    backup = Path(tempfile.mkdtemp(prefix="nutrikos_sinkron_"))
    for path, raw in originals.items():
        dest = backup / path.relative_to(root)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(raw)
    try:
        for path, result in outputs.items():
            path.write_text(result, encoding="utf-8")
    except OSError as exc:
        for path, raw in originals.items():
            path.write_bytes(raw)
        print("PATCH GAGAL:", exc)
        return 1
    for path in outputs:
        print("OK:", path.relative_to(root))
    print("Cadangan kode:", backup)
    print("Sinkronisasi tampilan jurnal selesai.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
