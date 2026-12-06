"""Patch integrasi V2 untuk snapshot app.py dan sanctuary.py yang dikirim pengguna.
Tidak menulis data jurnal atau nutrition.json. Jalankan sekali di root proyek.
"""
from pathlib import Path
import ast
import tempfile

EXPECTED = {'app.py': '53bd9d5dc0d8fa62a835f36157d43a0ee02200d50940da7c867a1d76b1da79a2',
 'nutrikos/sanctuary.py': '995d212b1ed913803fb1109d42181a97ed8f3e273a8466a3c41ae77b7de458b6'}

APP_REPL = [('    account_ui.header(DATA_DIR, account, data, tanggal, katalog, pindah_halaman)',
  '    from nutrikos.meal_builder_storage import baca_jurnal\n'
  '    from nutrikos.meal_builder_integration import gabungkan, baris_riwayat\n'
  '    try:\n'
  '        jurnal_builder = baca_jurnal(DATA_DIR, account)\n'
  '        catatan_gabungan = gabungkan(data["riwayat_log"], katalog, jurnal_builder)\n'
  '        jurnal_tersedia = True\n'
  '    except (ValueError, OSError, KeyError) as exc:\n'
  '        st.warning(f"Jurnal Meal Builder belum dapat dibaca: {exc}")\n'
  '        jurnal_builder = []\n'
  '        catatan_gabungan = gabungkan(data["riwayat_log"], katalog, [])\n'
  '        jurnal_tersedia = False\n'
  '\n'
  '    account_ui.header(DATA_DIR, account, data, tanggal, katalog, pindah_halaman)'),
 ('        halaman_beranda(data, katalog, tanggal, info_ceplok, transisi_maskot, urutan_transisi)',
  '        halaman_beranda(data, katalog, tanggal, info_ceplok, transisi_maskot, urutan_transisi,\n'
  '                         catatan_gabungan, jurnal_builder, jurnal_tersedia)'),
 ('    urutan_transisi: int,\n'
  ') -> None:\n'
  '    """Merender tiga kartu Bento dan empat folder navigasi."""\n'
  '    sanctuary.home(data, katalog, tanggal, info_ceplok, transisi_maskot, urutan_transisi,\n'
  '                   DATA_DIR, st.session_state["account"], pindah_halaman)',
  '    urutan_transisi: int,\n'
  '    catatan_gabungan=None, jurnal_builder=None, jurnal_tersedia=True,\n'
  ') -> None:\n'
  '    """Merender tiga kartu Bento dan empat folder navigasi."""\n'
  '    sanctuary.home(data, katalog, tanggal, info_ceplok, transisi_maskot, urutan_transisi,\n'
  '                   DATA_DIR, st.session_state["account"], pindah_halaman,\n'
  '                   catatan_gabungan, jurnal_builder, jurnal_tersedia)'),
 ('                    halaman_penyeimbang_mingguan(data, katalog, tanggal)',
  '                    with st.container(border=True):\n'
  '                        st.subheader("Jurnal pangan 7 hari · gabungan")\n'
  '                        st.caption("Menu lama dan Meal Builder. Daftar ini bukan penilaian kecukupan gizi.")\n'
  '                        baris = baris_riwayat(catatan_gabungan, tanggal)\n'
  '                        if baris:\n'
  '                            st.dataframe(baris, hide_index=True, width="stretch")\n'
  '                        else:\n'
  '                            st.caption("Belum ada catatan dalam rentang ini.")\n'
  '                        st.caption("Evaluasi model lama di bawah hanya membaca katalog/menu manual; tidak '
  'mencakup seluruh catatan.")\n'
  '                    halaman_penyeimbang_mingguan(data, katalog, tanggal)'),
 ('                    halaman_analisis(data, tanggal, katalog)',
  '                    with st.container(border=True):\n'
  '                        st.subheader("Riwayat pangan · gabungan")\n'
  '                        st.caption("Termasuk Meal Builder. Grafik model lama di bawah belum mencakup jurnal '
  'ini.")\n'
  '                        baris = baris_riwayat(catatan_gabungan)\n'
  '                        if baris:\n'
  '                            st.dataframe(baris, hide_index=True, width="stretch")\n'
  '                        else:\n'
  '                            st.caption("Belum ada catatan pangan.")\n'
  '                    halaman_analisis(data, tanggal, katalog)'),
 ('    # Lacak riwayat perpindahan halaman untuk animasi meluncur Si Ceplok',
  '    if jurnal_tersedia:\n'
  '        import json\n'
  '        st.sidebar.download_button(\n'
  '            "Unduh cadangan gabungan (JSON)",\n'
  '            json.dumps({"nutrition": data, "meal_builder_journal": jurnal_builder}, ensure_ascii=False, '
  'indent=2, allow_nan=False),\n'
  '            "nutrikos_cadangan_gabungan.json", "application/json", key="mb_backup_all",\n'
  '        )\n'
  '\n'
  '    # Lacak riwayat perpindahan halaman untuk animasi meluncur Si Ceplok'),
 ('    render_sidebar_progres(data, tanggal)\n',
  '    if jurnal_builder or not jurnal_tersedia:\n'
  '        st.sidebar.caption("Ringkasan model lama belum mencakup Meal Builder.")\n'
  '    else:\n'
  '        render_sidebar_progres(data, tanggal)\n')]

SAN_REPL = [('def render_calendar(data, catalog, selected):',
  'def render_calendar(data, catalog, selected, catatan_gabungan=None):'),
 ('    target = data["profil"].get("target_harian")\n    for week in calendar.Calendar',
  '    if catatan_gabungan is None:\n'
  '        from nutrikos.meal_builder_integration import gabungkan\n'
  '        catatan_gabungan = gabungkan(data["riwayat_log"], catalog, [])\n'
  '    warna = {"tercatat": "#A8C5D5", "kosong": "#DCE2E0"}\n'
  '    label = {"tercatat": "Ada catatan", "kosong": "Belum tercatat"}\n'
  '    for week in calendar.Calendar'),
 ('            state = day_status(data["riwayat_log"].get(iso, []), target, catalog)\n'
  '            days.append({"date": iso, "number": number, "status": state,\n'
  '                         "color": COLORS[state], "label": LABELS[state]})',
  '            state = "tercatat" if iso in catatan_gabungan else "kosong"\n'
  '            days.append({"date": iso, "number": number, "status": state,\n'
  '                         "color": warna[state], "label": label[state]})'),
 ('        f\'<span><i style="background:{COLORS[k]}"></i>{v}</span>\' for k, v in LABELS.items()) + \'</div>\')\n'
  '    st.caption("Klik tanggal untuk memilih catatan. Indikator adalah ringkasan data, bukan diagnosis.")',
  '        f\'<span><i style="background:{warna[k]}"></i>{v}</span>\' for k, v in label.items()) + \'</div>\')\n'
  '    st.caption("Warna menunjukkan ada atau belum adanya catatan, bukan kualitas makanan.")'),
 ('def calendar_preview(data, catalog, day, total, evaluation, navigate):\n'
  '    entries = data["riwayat_log"].get(day, [])\n'
  '    with st.container(key="calendar_preview", gap="small"):\n'
  '        st.html(\'<div class="mini-title">Intip Catatan Tanggal Terpilih</div>\')\n'
  '        st.caption(day)\n'
  '        st.html(f\'<div class="preview-totals">{total["kalori_kkal"]:,.0f} kkal\'\n'
  '                f\'<span>{evaluation["jumlah_terpenuhi"]}/5 pilar</span></div>\')\n'
  '        if entries:\n'
  '            names = list(dict.fromkeys(item["nama_makanan"] for item in entries))\n'
  '            st.html(\'<ul class="preview-menu">\' + \'\'.join(f\'<li>{escape(name)}</li>\' for name in '
  "names[:3]) + '</ul>')\n"
  '            if len(names) > 3:\n'
  '                st.caption(f"+{len(names) - 3} menu lainnya")\n'
  '        else:\n'
  '            st.caption("Belum ada makanan tercatat pada tanggal ini.")\n'
  '            st.button("+ Catat di Tanggal Ini", key="preview_add_meal", width="stretch",\n'
  '                      on_click=navigate, args=("Catatan Makanan",))\n'
  '    month = st.session_state["calendar_month"]\n'
  '    streak, healthy = month_consistency(data, catalog, month)\n'
  '    left, right = st.columns(2, gap="small")\n'
  '    left.html(f\'<div class="consistency-box"><span>🔥 Streak Catat</span><strong>{streak} '
  "hari</strong></div>')\n"
  '    right.html(f\'<div class="consistency-box"><span>🌿 Hari Sehat</span><strong>{healthy} '
  "hari</strong></div>')\n"
  '    st.caption("Streak dihitung hingga catatan terakhir pada bulan yang tampil.")',
  'def calendar_preview(data, catalog, day, total, evaluation, navigate, catatan_gabungan=None):\n'
  '    if catatan_gabungan is None:\n'
  '        from nutrikos.meal_builder_integration import gabungkan\n'
  '        catatan_gabungan = gabungkan(data["riwayat_log"], catalog, [])\n'
  '    with st.container(key="calendar_preview", gap="small"):\n'
  '        st.html(\'<div class="mini-title">Intip Catatan Tanggal Terpilih</div>\')\n'
  '        st.caption(day)\n'
  '        baris = catatan_gabungan.get(day, {})\n'
  '        names = baris.get("nama", [])\n'
  '        if names:\n'
  '            st.html(\'<ul class="preview-menu">\' + \'\'.join(f\'<li>{escape(name)}</li>\' for name in '
  "names[:3]) + '</ul>')\n"
  '            if len(names) > 3:\n'
  '                st.caption(f"+{len(names) - 3} makanan / minuman lainnya")\n'
  '            st.caption("Menu lama dan Meal Builder")\n'
  '        else:\n'
  '            st.caption("Belum ada catatan pada tanggal ini.")\n'
  '        st.button("Buka Catatan Makanan", key="preview_add_meal", width="stretch",\n'
  '                  on_click=navigate, args=("Catatan Makanan",))'),
 ('def home(data, catalog, day, info, transition, sequence, root, account, navigate):',
  'def home(data, catalog, day, info, transition, sequence, root, account, navigate,\n'
  '         catatan_gabungan=None, jurnal_builder=None, jurnal_tersedia=True):'),
 ('        render_calendar(data, catalog, day)',
  '        render_calendar(data, catalog, day, catatan_gabungan)\n'
  '        if not jurnal_tersedia:\n'
  '            st.caption("Kalender hanya menampilkan catatan lama karena jurnal belum dapat dibaca.")'),
 ('        calendar_preview(data, catalog, day, total, evaluation, navigate)',
  '        calendar_preview(data, catalog, day, total, evaluation, navigate, catatan_gabungan)'),
 ('    nutrition_guide(data, catalog, day, total, evaluation)\n    folders =',
  '    if jurnal_builder:\n'
  '        st.caption("Panel gizi model lama hanya mencakup menu katalog/manual, bukan seluruh jurnal '
  'gabungan.")\n'
  '    nutrition_guide(data, catalog, day, total, evaluation)\n'
  '    folders ='),
 ('    columns = st.columns(3, gap="medium")\n    left_stack',
  '    if jurnal_builder or not jurnal_tersedia:\n'
  '        st.info("Catatan gabungan tersedia di kalender dan preview. Panel gizi lama belum mencakup Meal '
  'Builder.")\n'
  '    columns = st.columns(3, gap="medium")\n'
  '    left_stack')]

MODULE = ('"""Ringkasan catatan pangan gabungan; tidak mengubah data atau menghitung kecukupan."""\n'
 'from nutrikos.balance import komponen_entri, peta_katalog\n'
 '\n'
 'KELOMPOK = {\n'
 '    "Makanan Pokok": "Makanan pokok", "Makanan pokok": "Makanan pokok",\n'
 '    "Lauk Pauk": "Lauk pauk", "Lauk hewani": "Lauk pauk", "Lauk nabati": "Lauk pauk",\n'
 '    "Sayur-mayur": "Sayuran", "Sayuran": "Sayuran", "Buah-buahan": "Buah-buahan",\n'
 '    "Susu": "Susu dan olahannya", "Minuman": "Minuman",\n'
 '}\n'
 '\n'
 '\n'
 'def gabungkan(riwayat_log, katalog, jurnal):\n'
 '    """Hasil per tanggal berisi nama pangan dan kelompok yang tercatat saja."""\n'
 '    hasil = {}\n'
 '    peta = peta_katalog(katalog)\n'
 '    def tambah(hari, nama, kelompok):\n'
 '        baris = hasil.setdefault(hari, {"nama": [], "kelompok": []})\n'
 '        if nama not in baris["nama"]:\n'
 '            baris["nama"].append(nama)\n'
 '        for k in kelompok:\n'
 '            label = KELOMPOK.get(k, k)\n'
 '            if label not in baris["kelompok"]:\n'
 '                baris["kelompok"].append(label)\n'
 '    for hari, entri in riwayat_log.items():\n'
 '        for item in entri:\n'
 '            tambah(hari, item["nama_makanan"], komponen_entri(item, peta))\n'
 '    for catatan in jurnal:\n'
 '        for b in catatan["komponen"]:\n'
 '            tambah(catatan["tanggal"], b["nama"], [b["kategori"]])\n'
 '    return hasil\n'
 '\n'
 '\n'
 'def baris_riwayat(gabungan, tanggal=None):\n'
 '    """Jika tanggal diberikan, pilih tujuh hari hingga tanggal tersebut."""\n'
 '    from nutrikos.balance import rentang_mingguan\n'
 '    rentang = set(rentang_mingguan(tanggal)) if tanggal else None\n'
 '    return [{"Tanggal": d, "Makanan / minuman": " · ".join(v["nama"]),\n'
 '             "Kelompok tercatat": " · ".join(v["kelompok"])}\n'
 '            for d, v in sorted(gabungan.items(), reverse=True)\n'
 '            if rentang is None or d in rentang]\n')

def ubah(teks, pasangan):
    for lama, baru in pasangan:
        if teks.count(lama) != 1:
            raise ValueError("Versi kode berbeda atau patch sudah diterapkan. Tidak ada file diubah.")
        teks = teks.replace(lama, baru, 1)
    ast.parse(teks)
    return teks


def main():
    root = Path(__file__).resolve().parent
    app = root / "app.py"
    san = root / "nutrikos" / "sanctuary.py"
    mod = root / "nutrikos" / "meal_builder_integration.py"
    try:
        if mod.exists():
            raise ValueError("Modul integrasi sudah ada. Jangan ulangi patch.")
        ui = (root / "nutrikos" / "meal_builder_ui.py").read_text(encoding="utf-8-sig")
        if "def tampilkan_catatan_gabungan(" not in ui or not (root / "nutrikos" / "meal_builder_storage.py").exists():
            raise ValueError("Modul Meal Builder belum lengkap.")
        old_app = app.read_bytes()
        old_san = san.read_bytes()
        app_text = app.read_text(encoding="utf-8-sig")
        san_text = san.read_text(encoding="utf-8-sig")
        import hashlib
        for name, content in (("app.py", app_text), ("nutrikos/sanctuary.py", san_text)):
            if hashlib.sha256(content.encode("utf-8")).hexdigest() != EXPECTED[name]:
                raise ValueError(f"{name} berbeda dari file yang dikirim. Tidak ada file diubah.")
        baru_app = ubah(app_text, APP_REPL)
        baru_san = ubah(san_text, SAN_REPL)
        ast.parse(MODULE)
        backup = Path(tempfile.mkdtemp(prefix="nutrikos_integrasi_backup_"))
        (backup / "app.py").write_bytes(old_app)
        (backup / "sanctuary.py").write_bytes(old_san)
        try:
            for path, text, original in ((app, baru_app, old_app), (san, baru_san, old_san)):
                if b"\r\n" in original:
                    text = text.replace("\n", "\r\n")
                encoding = "utf-8-sig" if original.startswith(b"\xef\xbb\xbf") else "utf-8"
                path.write_bytes(text.encode(encoding))
            mod.write_text(MODULE, encoding="utf-8")
        except OSError:
            app.write_bytes(old_app)
            san.write_bytes(old_san)
            mod.unlink(missing_ok=True)
            raise
    except (OSError, ValueError, SyntaxError) as exc:
        print(f"PATCH GAGAL: {exc}")
        return 1
    for p in (app, san, mod):
        print("OK:", p.relative_to(root))
    print("Cadangan kode:", backup)
    print("Integrasi jurnal berhasil. Jalankan Streamlit untuk menguji.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
