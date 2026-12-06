"""Ringkasan catatan pangan gabungan; tidak mengubah data atau menghitung kecukupan."""
from nutrikos.balance import komponen_entri, peta_katalog

KELOMPOK = {
    "Makanan Pokok": "Makanan pokok", "Makanan pokok": "Makanan pokok",
    "Lauk Pauk": "Lauk pauk", "Lauk hewani": "Lauk pauk", "Lauk nabati": "Lauk pauk",
    "Sayur-mayur": "Sayuran", "Sayuran": "Sayuran", "Buah-buahan": "Buah-buahan",
    "Susu": "Susu dan olahannya", "Minuman": "Minuman",
}


def gabungkan(riwayat_log, katalog, jurnal):
    """Hasil per tanggal berisi nama pangan dan kelompok yang tercatat saja."""
    hasil = {}
    peta = peta_katalog(katalog)
    def tambah(hari, nama, kelompok):
        baris = hasil.setdefault(hari, {"nama": [], "kelompok": []})
        if nama not in baris["nama"]:
            baris["nama"].append(nama)
        for k in kelompok:
            label = KELOMPOK.get(k, k)
            if label not in baris["kelompok"]:
                baris["kelompok"].append(label)
    for hari, entri in riwayat_log.items():
        for item in entri:
            tambah(hari, item["nama_makanan"], komponen_entri(item, peta))
    for catatan in jurnal:
        for b in catatan["komponen"]:
            tambah(catatan["tanggal"], b["nama"], [b["kategori"]])
    return hasil


def baris_riwayat(gabungan, tanggal=None):
    """Jika tanggal diberikan, pilih tujuh hari hingga tanggal tersebut."""
    from nutrikos.balance import rentang_mingguan
    rentang = set(rentang_mingguan(tanggal)) if tanggal else None
    return [{"Tanggal": d, "Makanan / minuman": " · ".join(v["nama"]),
             "Kelompok tercatat": " · ".join(v["kelompok"])}
            for d, v in sorted(gabungan.items(), reverse=True)
            if rentang is None or d in rentang]
