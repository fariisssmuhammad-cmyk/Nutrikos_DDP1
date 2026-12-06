"""Pembaruan ringkasan jurnal gabungan. Jalankan dari root NutriKos.
Tidak menulis data akun atau katalog. Menolak versi sumber yang berbeda.
"""
import ast
import hashlib
from pathlib import Path
import tempfile
import shutil

CHANGES = {'app.py': ('3d48d7db649272ff5e7f714285c8db7c19571df4502e98b09d36c9410f3f5553',
            [(390,
              391,
              'def halaman_log(data: dict[str, Any], katalog: list[dict[str, Any]], tanggal: str,\n'
              '                cakupan="tanpa_builder") -> None:\n'),
             (508,
              515,
              '        if cakupan != "tanpa_builder":\n'
              '            st.info("Ringkasan model lama tidak ditampilkan karena tidak mencakup seluruh '
              'catatan yang tersedia.")\n'
              '        else:\n'
              '            with st.expander("Informasi sistem lama (belum mencakup Meal Builder)"):\n'
              '                st.caption("Data Meal Builder belum masuk ke analisis lama. Hasilnya bukan '
              'gambaran seluruh asupan.")\n'
              '                if mingguan["mode_wajib_serat_besok"]:\n'
              '                    st.warning(\n'
              '                        f"**Pengingat Penyeimbang Mingguan:** {mingguan[\'aturan_besok\']}",\n'
              '                        icon=":material/tips_and_updates:",\n'
              '                    )\n'),
             (516,
              518,
              '                panel_status_4s5s(eval_4s5s)\n'
              '                ringkasan(entri, target, katalog)\n'),
             (854,
              855,
              '    from nutrikos.meal_builder_integration import (gabungkan, baris_riwayat, cakupan_jurnal, '
              'kelompok_periode)\n'),
             (859, 860, '    except (KesalahanData, ValueError, OSError, KeyError) as exc:\n'),
             (864,
              864,
              '\n'
              '    cakupan_mingguan = cakupan_jurnal(jurnal_builder, jurnal_tersedia, tanggal, '
              'mingguan=True)\n'
              '    cakupan_semua = cakupan_jurnal(jurnal_builder, jurnal_tersedia)\n'),
             (962, 963, '                    halaman_log(data, katalog, tanggal, cakupan_mingguan)\n'),
             (972,
              974,
              '                        kelompok = kelompok_periode(catatan_gabungan, tanggal)\n'
              '                        st.text("Kelompok tercatat: " + (" · ".join(kelompok) if kelompok '
              'else "Belum diketahui"))\n'
              '                        if cakupan_mingguan != "tanpa_builder":\n'
              '                            st.info("Evaluasi model lama tidak ditampilkan untuk periode ini '
              'karena data gabungan belum lengkap.")\n'
              '                    if cakupan_mingguan == "tanpa_builder":\n'
              '                        halaman_penyeimbang_mingguan(data, katalog, tanggal)\n'),
             (977,
              978,
              '                        st.caption("Termasuk Meal Builder. Kelompok dan sumber catatan '
              'ditampilkan tanpa penilaian kecukupan.")\n'),
             (983,
              984,
              '                    if cakupan_semua == "tanpa_builder":\n'
              '                        halaman_analisis(data, tanggal, katalog)\n'
              '                    else:\n'
              '                        st.info("Grafik dan rekap model lama tidak ditampilkan karena belum '
              'mencakup seluruh sumber catatan.")\n')]),
 'nutrikos/meal_builder_integration.py': ('81ba630c8267806942c637e237f39791d9e9ddefd7b9178d1d52b332745e2be0',
                                          [(8, 8, '    "Bumbu dan pelengkap": "Bumbu dan pelengkap",\n'),
                                           (15,
                                            17,
                                            '    def tambah(hari, nama, kelompok, sumber):\n'
                                            '        baris = hasil.setdefault(hari, {"nama": [], "kelompok": '
                                            '[], "sumber": []})\n'
                                            '        if sumber not in baris["sumber"]:\n'
                                            '            baris["sumber"].append(sumber)\n'),
                                           (25,
                                            26,
                                            '            tambah(hari, item["nama_makanan"], '
                                            'komponen_entri(item, peta), "Katalog / manual")\n'),
                                           (28,
                                            29,
                                            '            tambah(catatan["tanggal"], b["nama"], '
                                            '[b["kategori"]], "Meal Builder")\n'),
                                           (37,
                                            38,
                                            '             "Kelompok tercatat": " · ".join(v["kelompok"]) or '
                                            '"Belum diketahui",\n'
                                            '             "Sumber": " · ".join(v.get("sumber", []))}\n'),
                                           (40,
                                            40,
                                            '\n'
                                            '\n'
                                            'def cakupan_jurnal(jurnal, jurnal_tersedia=True, tanggal=None, '
                                            'mingguan=False):\n'
                                            '    """Tentukan apakah catatan Meal Builder ada pada periode '
                                            'yang dipilih."""\n'
                                            '    if not jurnal_tersedia:\n'
                                            '        return "tidak_tersedia"\n'
                                            '    if tanggal is None:\n'
                                            '        return "ada_builder" if jurnal else "tanpa_builder"\n'
                                            '    if mingguan:\n'
                                            '        from nutrikos.balance import rentang_mingguan\n'
                                            '        hari = set(rentang_mingguan(tanggal))\n'
                                            '    else:\n'
                                            '        hari = {tanggal}\n'
                                            '    return "ada_builder" if any(c["tanggal"] in hari for c in '
                                            'jurnal) else "tanpa_builder"\n'
                                            '\n'
                                            '\n'
                                            'def kelompok_periode(gabungan, tanggal=None):\n'
                                            '    """Daftar kelompok yang tercatat, bukan ukuran kecukupan '
                                            'atau jumlah konsumsi."""\n'
                                            '    from nutrikos.balance import rentang_mingguan\n'
                                            '    hari = set(rentang_mingguan(tanggal)) if tanggal else None\n'
                                            '    return sorted({k for d, v in gabungan.items() if hari is '
                                            'None or d in hari\n'
                                            '                   for k in v["kelompok"]})\n')])}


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

    backup = Path(tempfile.mkdtemp(prefix="nutrikos_ringkasan_"))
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
    print("Ringkasan jurnal gabungan diperbarui.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
