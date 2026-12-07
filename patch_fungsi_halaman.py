"""Pisahkan fungsi halaman jurnal tanpa mengubah penyimpanan."""
import ast
import hashlib
from pathlib import Path
import tempfile

CHANGES = {'app.py': ('2c15fc3d60d92d542f853836365e30b2f19569e8eb15cb0d02c565f9c12a448b',
            [(918,
              939,
              '    # Status jurnal konsisten untuk seluruh metode pencatatan.\n'
              '    info_ceplok = status_jurnal(catatan_gabungan, tanggal, jurnal_tersedia)\n'),
             (964,
              968,
              '                    sanctuary.profile_journal_statistics(DATA_DIR, account, '
              'catatan_gabungan, jurnal_tersedia)\n'),
             (976,
              990,
              '                    sanctuary.render_weekly_journal(catatan_gabungan, tanggal, '
              'jurnal_tersedia)\n'),
             (991,
              1003,
              '                    sanctuary.render_history_journal(catatan_gabungan, tanggal, '
              'jurnal_tersedia)\n'),
             (1010, 1016, '            info_ceplok,\n')]),
 'nutrikos/sanctuary.py': ('8ab39110b7846ec6595c8232e4daa6709e5caf824c2974b3b88d78206dbdb257',
                           [(614, 615, ''),
                            (627,
                             652,
                             '        st.html(\'<div class="eyebrow">02 · Teman dapurmu</div><div '
                             'class="card-title">Si Ceplok & teman jurnal</div>\')\n'
                             '        tampilkan_maskot_ceplok(info, mode="hero", transisi=transition, '
                             'urutan_transisi=sequence)\n'
                             '        journal_assistant_widgets(day, catalog)\n'),
                            (660, 666, ''),
                            (693,
                             702,
                             'def profile_journal_statistics(root, account, gabungan, tersedia=True):\n'
                             '    """Statistik perjalanan, khusus profil; bukan ringkasan mingguan."""\n'
                             '    from nutrikos.meal_builder_integration import perjalanan_jurnal\n'
                             '    stats = perjalanan_jurnal(gabungan)\n'
                             '    st.subheader("Kartu Warga Kos & Perjalanan Jurnal")\n'
                             '    with st.container(key="journey_banner"):\n'
                             '        badge(root, account)\n'
                             '        cols = st.columns(2)\n'
                             '        cols[0].metric("Tanggal dengan catatan", stats["hari"])\n'
                             '        cols[1].metric("Momen foto kuliner", len(accounts.journal(root, '
                             'account)))\n'
                             '        st.caption("Catatan pertama: " + (stats["awal"] or "Belum ada"))\n'
                             '        st.caption("Catatan terbaru: " + (stats["akhir"] or "Belum '
                             'ada"))\n'
                             '        if not tersedia:\n'
                             '            st.caption("Sebagian jurnal belum bisa dibaca; informasi '
                             'sementara.")\n'),
                            (704,
                             718,
                             'def render_weekly_journal(gabungan, tanggal, tersedia=True):\n'
                             '    """Matriks kelompok pangan pada tujuh tanggal, tanpa skor atau '
                             'target."""\n'
                             '    from nutrikos.meal_builder_integration import matriks_mingguan\n'
                             '    hari, rows = matriks_mingguan(gabungan, tanggal)\n'
                             '    st.header("Variasi pangan mingguan")\n'
                             '    with st.container(border=True):\n'
                             '        st.subheader("Kelompok pangan yang tercatat")\n'
                             '        st.caption(f"{hari[0]} sampai {hari[-1]} · ✓ tercatat; — tidak '
                             'tercatat. Bukan ukuran kecukupan.")\n'
                             '        st.dataframe(rows, hide_index=True, width="stretch")\n'
                             '        if not tersedia:\n'
                             '            st.caption("Sebagian jurnal belum dapat dibaca.")\n'
                             '    with st.container(border=True):\n'
                             '        st.subheader("Cerita menu minggu ini")\n'
                             '        for d in reversed(hari):\n'
                             '            names = gabungan.get(d, {}).get("nama", [])\n'
                             '            if names:\n'
                             '                st.caption(d)\n'
                             '                st.text(" · ".join(names))\n'
                             '        if not any(gabungan.get(d, {}).get("nama") for d in hari):\n'
                             '            st.caption("Belum ada catatan dalam rentang ini.")\n'
                             '        st.caption("Catatan menggambarkan makanan yang ditulis, bukan '
                             'seluruh konsumsi.")\n'
                             '\n'
                             '\n'
                             'def render_history_journal(gabungan, tanggal, tersedia=True):\n'
                             '    """Eksplorasi riwayat melalui rentang tanggal, pencarian, dan grafik '
                             'nama pangan."""\n'
                             '    import pandas as pd\n'
                             '    from nutrikos.meal_builder_integration import filter_riwayat, '
                             'frekuensi_nama\n'
                             '    st.header("Analisis & riwayat jurnal")\n'
                             '    if not tersedia:\n'
                             '        st.caption("Sebagian jurnal belum bisa dibaca; hasil '
                             'sementara.")\n'
                             '    if not gabungan:\n'
                             '        st.caption("Belum ada catatan pangan untuk ditampilkan.")\n'
                             '        return\n'
                             '    days = sorted(date.fromisoformat(d) for d in gabungan)\n'
                             '    active = date.fromisoformat(tanggal)\n'
                             '    minimum, maximum = min(days[0], active), max(days[-1], active)\n'
                             '    with st.container(border=True):\n'
                             '        st.subheader("Filter riwayat")\n'
                             '        period = st.date_input("Rentang tanggal", value=(days[0], '
                             'days[-1]),\n'
                             '                               min_value=minimum, max_value=maximum, '
                             'key="journal_history_range")\n'
                             '        query = st.text_input("Cari nama makanan", placeholder="Contoh: '
                             'nasi, telur", key="journal_history_query")\n'
                             '        if not isinstance(period, (tuple, list)) or len(period) != 2:\n'
                             '            st.caption("Pilih tanggal awal dan akhir.")\n'
                             '            return\n'
                             '        rows = filter_riwayat(gabungan, period[0].isoformat(), '
                             'period[1].isoformat(), query)\n'
                             '    if not rows:\n'
                             '        st.caption("Tidak ada catatan yang cocok dengan filter.")\n'
                             '        return\n'
                             '    with st.container(border=True):\n'
                             '        st.subheader("Grafik isi jurnal")\n'
                             '        graph = pd.DataFrame([{"Tanggal": r["Tanggal"], "Nama pangan '
                             'tercatat": len(r["nama"])} for r in reversed(rows)])\n'
                             '        st.bar_chart(graph, x="Tanggal", y="Nama pangan tercatat", '
                             'color="#729DBB")\n'
                             '        st.caption("Jumlah nama berbeda per tanggal dalam hasil filter; '
                             'bukan porsi atau jumlah konsumsi.")\n'
                             '        st.subheader("Nama yang muncul di beberapa tanggal")\n'
                             '        st.dataframe(frekuensi_nama(rows), hide_index=True, '
                             'width="stretch")\n'
                             '    with st.container(border=True):\n'
                             '        st.subheader("Riwayat sesuai filter")\n'
                             '        st.dataframe([{"Tanggal": r["Tanggal"], "Nama pangan": " · '
                             '".join(r["nama"]),\n'
                             '                       "Sumber pada tanggal itu": " · '
                             '".join(r["sumber"])} for r in rows],\n'
                             '                     hide_index=True, width="stretch")\n'
                             '        st.caption("Komposisi gizi gabungan belum tersedia.")\n')]),
 'nutrikos/meal_builder_integration.py': ('774c9b39b9b18d5aff611d498929472b9f247d7c59755340f73a9e525b5c2ff3',
                                          [(90,
                                            90,
                                            '\n'
                                            '\n'
                                            'def perjalanan_jurnal(gabungan):\n'
                                            '    hari = sorted(d for d, v in gabungan.items() if '
                                            'v.get("nama"))\n'
                                            '    return {"hari": len(hari), "awal": hari[0] if hari '
                                            'else None,\n'
                                            '            "akhir": hari[-1] if hari else None}\n'
                                            '\n'
                                            '\n'
                                            'def matriks_mingguan(gabungan, tanggal):\n'
                                            '    from nutrikos.balance import rentang_mingguan\n'
                                            '    hari = rentang_mingguan(tanggal)\n'
                                            '    kelompok = list(dict.fromkeys(KELOMPOK.values()))\n'
                                            '    kelompok += sorted({k for d in hari for k in '
                                            'gabungan.get(d, {}).get("kelompok", [])} - set(kelompok))\n'
                                            '    rows = [{"Kelompok": k, **{d[5:]: "✓" if k in '
                                            'gabungan.get(d, {}).get("kelompok", []) else "—" for d in '
                                            'hari}}\n'
                                            '            for k in kelompok]\n'
                                            '    return hari, rows\n'
                                            '\n'
                                            '\n'
                                            'def filter_riwayat(gabungan, awal, akhir, query=""):\n'
                                            '    query = query.strip().casefold()\n'
                                            '    rows = []\n'
                                            '    for d, v in sorted(gabungan.items(), reverse=True):\n'
                                            '        if not awal <= d <= akhir:\n'
                                            '            continue\n'
                                            '        names = [n for n in v.get("nama", []) if query in '
                                            'n.casefold()]\n'
                                            '        if names:\n'
                                            '            rows.append({"Tanggal": d, "nama": names, '
                                            '"sumber": list(v.get("sumber", []))})\n'
                                            '    return rows\n'
                                            '\n'
                                            '\n'
                                            'def frekuensi_nama(rows):\n'
                                            '    counts = {}\n'
                                            '    for r in rows:\n'
                                            '        for n in set(r["nama"]):\n'
                                            '            counts[n] = counts.get(n, 0) + 1\n'
                                            '    return [{"Nama pangan": n, "Tanggal tercatat": count} '
                                            'for n, count in\n'
                                            '            sorted(counts.items(), key=lambda item: '
                                            '(-item[1], item[0].casefold()))]\n')])}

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

    backup = Path(tempfile.mkdtemp(prefix="nutrikos_redesign_"))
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
    print("Diferensiasi halaman jurnal selesai.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
