"""Finalisasi fungsi jurnal: asal per item, filter metode, dan akses riwayat."""
import ast
import hashlib
from pathlib import Path
import tempfile

CHANGES = {'nutrikos/meal_builder_integration.py': ['b8377e645d3b35cad02043c25aae911b85605e9caa7f02881ccb4ef488443107',
                                          [('    def tambah(hari, nama, kelompok, sumber):\n'
                                            '        baris = hasil.setdefault(hari, {"nama": [], "kelompok": '
                                            '[], "sumber": []})',
                                            '    def tambah(hari, nama, kelompok, sumber, waktu=None):\n'
                                            '        baris = hasil.setdefault(hari, {"nama": [], "kelompok": '
                                            '[], "sumber": [], "detail": []})\n'
                                            '        # Simpan asal setiap item, bukan hanya daftar sumber '
                                            'per tanggal.\n'
                                            '        kelompok = list(dict.fromkeys(KELOMPOK.get(k, k) for k '
                                            'in kelompok))\n'
                                            '        baris["detail"].append({"nama": nama, "kelompok": '
                                            'kelompok,\n'
                                            '                               "sumber": sumber, "waktu": '
                                            'waktu})'),
                                           ('            tambah(hari, item["nama_makanan"], '
                                            'komponen_entri(item, peta), "Katalog / manual")',
                                            '            ident = str(item.get("id_makanan", ""))\n'
                                            '            sumber = "Manual" if ident.startswith("MANUAL-") '
                                            'else "Katalog"\n'
                                            '            tambah(hari, item["nama_makanan"], '
                                            'komponen_entri(item, peta), sumber)'),
                                           ('            tambah(catatan["tanggal"], b["nama"], '
                                            '[b["kategori"]], "Meal Builder")',
                                            '            tambah(catatan["tanggal"], b["nama"], '
                                            '[b["kategori"]],\n'
                                            '                   "Meal Builder", catatan.get("waktu"))'),
                                           ('def filter_riwayat(gabungan, awal, akhir, query=""):\n'
                                            '    query = query.strip().casefold()\n'
                                            '    rows = []\n'
                                            '    for d, v in sorted(gabungan.items(), reverse=True):\n'
                                            '        if not awal <= d <= akhir:\n'
                                            '            continue\n'
                                            '        names = [n for n in v.get("nama", []) if query in '
                                            'n.casefold()]\n'
                                            '        if names:\n'
                                            '            rows.append({"Tanggal": d, "nama": names, "sumber": '
                                            'list(v.get("sumber", []))})\n'
                                            '    return rows',
                                            'def filter_riwayat(gabungan, awal, akhir, query="", '
                                            'sumber="Semua"):\n'
                                            '    """Pilih item dahulu, lalu rangkum tanggal dari item yang '
                                            'benar-benar cocok."""\n'
                                            '    query = query.strip().casefold()\n'
                                            '    rows = []\n'
                                            '    for d, v in sorted(gabungan.items(), reverse=True):\n'
                                            '        if not awal <= d <= akhir:\n'
                                            '            continue\n'
                                            '        detail = [item for item in v.get("detail", [])\n'
                                            '                  if query in item["nama"].casefold()\n'
                                            '                  and (sumber == "Semua" or item["sumber"] == '
                                            'sumber)]\n'
                                            '        if detail:\n'
                                            '            rows.append({"Tanggal": d,\n'
                                            '                         "nama": '
                                            'list(dict.fromkeys(item["nama"] for item in detail)),\n'
                                            '                         "sumber": '
                                            'list(dict.fromkeys(item["sumber"] for item in detail)),\n'
                                            '                         "detail": detail})\n'
                                            '    return rows\n'
                                            '\n'
                                            '\n'
                                            'def detail_riwayat(rows):\n'
                                            '    """Satu baris per item tersimpan; waktu yang tidak tersedia '
                                            'tetap tidak diketahui."""\n'
                                            '    return [{"Tanggal": row["Tanggal"], "Makanan": '
                                            'item["nama"],\n'
                                            '             "Metode input": item["sumber"],\n'
                                            '             "Waktu makan": item["waktu"] or "Tidak dicatat",\n'
                                            '             "Kelompok": " · ".join(item["kelompok"]) or "Belum '
                                            'diketahui"}\n'
                                            '            for row in rows for item in row["detail"]]')]],
 'nutrikos/sanctuary.py': ['6ac969c9d1f76a57d4c1f4008e17814a8f5b35396c97c5ffbeaf4ff529c466d0',
                           [('from nutrikos.meal_builder_integration import filter_riwayat, frekuensi_nama',
                             'from nutrikos.meal_builder_integration import filter_riwayat, frekuensi_nama, '
                             'detail_riwayat'),
                            ('        query = st.text_input("Cari nama makanan", placeholder="Contoh: nasi, '
                             'telur", key="journal_history_query")',
                             '        query = st.text_input("Cari nama makanan", placeholder="Contoh: nasi, '
                             'telur", key="journal_history_query")\n'
                             '        sumber = st.selectbox("Metode pencatatan", ["Semua", "Meal Builder", '
                             '"Katalog", "Manual"],\n'
                             '                              key="journal_history_source")'),
                            ('        rows = filter_riwayat(gabungan, period[0].isoformat(), '
                             'period[1].isoformat(), query)',
                             '        rows = filter_riwayat(gabungan, period[0].isoformat(), '
                             'period[1].isoformat(), query, sumber)'),
                            ('        st.subheader("Grafik isi jurnal")',
                             '        st.subheader("Nama pangan dalam hasil pencarian")'),
                            ('        st.dataframe([{"Tanggal": r["Tanggal"], "Nama pangan": " · '
                             '".join(r["nama"]),\n'
                             '                       "Sumber pada tanggal itu": " · ".join(r["sumber"])} for '
                             'r in rows],\n'
                             '                     hide_index=True, width="stretch")',
                             '        st.dataframe(detail_riwayat(rows), hide_index=True, width="stretch")'),
                            ('("Penyeimbang Mingguan & 4S5S", "Penyeimbang 4S5S", "Lihat keragaman menu '
                             'mingguan.")',
                             '("Penyeimbang Mingguan & 4S5S", "Variasi Pangan Mingguan", "Lihat kelompok '
                             'pangan dalam jurnal tujuh hari.")')]],
 'app.py': ['c5868e57444c3560f59add6ede915958cdbca4a29b58766aa740a7c4d4e7f614',
            [('                elif not data["profil"]:\n                    st.info(',
              '                elif halaman == "Catatan Makanan" and not data["profil"]:\n'
              '                    st.info('),
             ('"Penyeimbang Mingguan & 4S5S": "🥗  Penyeimbang 4S5S",',
              '"Penyeimbang Mingguan & 4S5S": "🥗  Variasi Pangan Mingguan",'),
             ('("mingguan", "📁 Folder 03 · Penyeimbang Mingguan & 4S5S")',
              '("mingguan", "📁 Folder 03 · Variasi Pangan Mingguan")'),
             ('        st.caption("Ringkasan ini menunjukkan kelompok pangan yang tercatat, bukan penilaian '
              'kecukupan gizi.")\n'
              '        if cakupan != "tanpa_builder":\n'
              '            st.caption("Data komposisi pangan belum lengkap; ringkasan ini menggunakan '
              'kelompok tercatat.")\n'
              '        else:',
              '        st.caption("Kelompok berdasarkan catatan yang tersedia; bukan penilaian kecukupan '
              'gizi.")\n'
              '        if cakupan == "tanpa_builder":')]]}

def main():
    root = Path(__file__).resolve().parent
    originals, outputs = {}, {}
    try:
        for name, (expected, pairs) in CHANGES.items():
            path = root / name
            raw = path.read_bytes()
            old = path.read_text(encoding="utf-8-sig")
            if hashlib.sha256(old.encode("utf-8")).hexdigest() != expected:
                raise ValueError(f"Versi berbeda atau sudah diterapkan: {name}")
            result = old
            for before, after in pairs:
                if result.count(before) != 1:
                    raise ValueError(f"Bagian kode tidak unik: {name}")
                result = result.replace(before, after, 1)
            ast.parse(result, filename=name)
            if b"\r\n" in raw:
                result = result.replace("\n", "\r\n")
            originals[path] = raw
            outputs[path] = result.encode("utf-8-sig" if raw.startswith(b"\xef\xbb\xbf") else "utf-8")
        backup = Path(tempfile.mkdtemp(prefix="nutrikos_finalisasi_jurnal_"))
        for path, raw in originals.items():
            dest = backup / path.relative_to(root)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(raw)
        try:
            for path, result in outputs.items():
                path.write_bytes(result)
        except OSError:
            for path, raw in originals.items():
                path.write_bytes(raw)
            raise
    except (OSError, ValueError, SyntaxError) as exc:
        print("PATCH GAGAL:", exc)
        return 1
    for path in outputs:
        print("OK:", path.relative_to(root))
    print("Cadangan kode:", backup)
    print("Finalisasi fungsi jurnal berhasil.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
