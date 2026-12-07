"""Patch pencarian dan tombol hapus riwayat NutriKos. Jalankan sekali di root proyek."""
import ast
from pathlib import Path
import tempfile

REPLACEMENTS = {'app.py': [('        kelompok = tampilkan_catatan_gabungan(entri, katalog, tanggal)', '        def hapus_entri_lama(index, item):\n            # Callback berjalan sebelum rerun penuh; hanya hapus baris yang dipilih.\n            if 0 <= index < len(entri) and entri[index] is item:\n                entri.pop(index)\n                tandai_perubahan()\n\n        kelompok = tampilkan_catatan_gabungan(\n            entri, katalog, tanggal, hapus_entri_lama=hapus_entri_lama,\n        )')], 'nutrikos/meal_builder_ui.py': [('    for item in entri:\n        hasil.append({\n            "asal": "Katalog / manual",', '    for index, item in enumerate(entri):\n        hasil.append({\n            "index_lama": index,\n            "asal": "Manual" if item.get("id_makanan", "").startswith("MANUAL-") else "Katalog",'), ('def tampilkan_catatan_gabungan(entri, katalog, tanggal):', 'def tampilkan_catatan_gabungan(entri, katalog, tanggal, hapus_entri_lama=None):'), ('            else:\n                st.html(teks)\n    st.caption("Daftar ini menggabungkan', '            elif hapus_entri_lama is not None:\n                index = r["index_lama"]\n                info, aksi = st.columns([5, 1], vertical_alignment="center")\n                with info:\n                    st.html(teks)\n                with aksi:\n                    st.button("Hapus", key=prefix + f"legacy_{index}",\n                              help="Hapus catatan ini; simpan perubahan melalui sidebar.",\n                              on_click=hapus_entri_lama, args=(index, entri[index]))\n            else:\n                st.html(teks)\n    if entri and hapus_entri_lama is not None:\n        st.caption("Perubahan katalog/manual disimpan permanen lewat Simpan semua perubahan di sidebar.")\n    st.caption("Daftar ini menggabungkan')], 'nutrikos/meal_builder.py': [('def cari_bahan(query):\n    """Cari awalan kata dalam nama/alias, bukan potongan di tengah kata."""\n    import re\n\n    kata_query = re.findall(r"\\w+", query.casefold())\n    if not kata_query:\n        return []\n    hasil = []\n    for bahan in muat_katalog_bahan():\n        teks = [bahan["nama"], *bahan.get("alias", [])]\n        kata_bahan = [kata for t in teks for kata in re.findall(r"\\w+", t.casefold())]\n        if all(any(kata.startswith(q) for kata in kata_bahan) for q in kata_query):\n            hasil.append(bahan)\n    return hasil', 'def cari_bahan(query):\n    """Cari awalan kata; utamakan kecocokan nama di awal, lalu alias."""\n    import re\n\n    def token(teks):\n        return re.findall(r"\\w+", teks.casefold())\n\n    kata_query = token(query)\n    if not kata_query:\n        return []\n\n    def cocok(kata):\n        return all(any(k.startswith(q) for k in kata) for q in kata_query)\n\n    def awal(kata):\n        return len(kata) >= len(kata_query) and all(\n            k.startswith(q) for k, q in zip(kata, kata_query)\n        )\n\n    hasil = []\n    for bahan in muat_katalog_bahan():\n        nama = token(bahan["nama"])\n        alias = [token(a) for a in bahan.get("alias", [])]\n        semua = nama + [k for a in alias for k in a]\n        if not cocok(semua):\n            continue\n        if nama == kata_query:\n            prioritas = 0\n        elif awal(nama):\n            prioritas = 1\n        elif any(a == kata_query for a in alias):\n            prioritas = 2\n        elif any(awal(a) for a in alias):\n            prioritas = 3\n        elif cocok(nama):\n            prioritas = 4\n        elif any(cocok(a) for a in alias):\n            prioritas = 5\n        else:\n            prioritas = 6\n        hasil.append((prioritas, bahan))\n    # Sort stabil: urutan katalog dipertahankan bila relevansinya sama.\n    hasil.sort(key=lambda pasangan: pasangan[0])\n    return [bahan for _, bahan in hasil]')]}


def main():
    root = Path(__file__).resolve().parent
    changes = []
    try:
        for name, pairs in REPLACEMENTS.items():
            path = root / name
            original = path.read_bytes()
            content = path.read_text(encoding="utf-8-sig")
            for old, new in pairs:
                if content.count(old) != 1:
                    raise ValueError(f"{name}: bagian kode berbeda atau patch sudah diterapkan.")
                content = content.replace(old, new, 1)
            ast.parse(content)
            if b"\r\n" in original:
                content = content.replace("\n", "\r\n")
            encoding = "utf-8-sig" if original.startswith(b"\xef\xbb\xbf") else "utf-8"
            changes.append((path, original, content.encode(encoding)))
        backup = Path(tempfile.mkdtemp(prefix="nutrikos_search_history_backup_"))
        for path, original, _ in changes:
            dest = backup / path.relative_to(root)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(original)
        try:
            for path, _, content in changes:
                path.write_bytes(content)
        except OSError:
            for path, original, _ in changes:
                path.write_bytes(original)
            raise
    except (OSError, ValueError, SyntaxError) as exc:
        print(f"PATCH GAGAL: {exc}")
        return 1
    for path, _, _ in changes:
        print("OK:", path.relative_to(root))
    print("Cadangan kode:", backup)
    print("Patch pencarian dan riwayat berhasil.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
