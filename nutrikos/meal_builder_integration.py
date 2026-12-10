"""Ringkasan catatan pangan gabungan; tidak mengubah data atau menghitung kecukupan."""
from nutrikos.balance import komponen_entri, peta_katalog

KELOMPOK = {
    "Makanan Pokok": "Makanan pokok", "Makanan pokok": "Makanan pokok",
    "Lauk Pauk": "Lauk pauk", "Lauk hewani": "Lauk pauk", "Lauk nabati": "Lauk pauk",
    "Sayur-mayur": "Sayuran", "Sayuran": "Sayuran", "Buah-buahan": "Buah-buahan",
    "Susu": "Susu dan olahannya", "Minuman": "Minuman",
    "Bumbu dan pelengkap": "Bumbu dan pelengkap",
}


def gabungkan(riwayat_log, katalog, jurnal):
    """Hasil per tanggal berisi nama pangan dan kelompok yang tercatat saja."""
    hasil = {}
    peta = peta_katalog(katalog)
    def tambah(hari, nama, kelompok, sumber, waktu=None):
        baris = hasil.setdefault(hari, {"nama": [], "kelompok": [], "sumber": [], "detail": []})
        # Simpan asal setiap item, bukan hanya daftar sumber per tanggal.
        kelompok = list(dict.fromkeys(KELOMPOK.get(k, k) for k in kelompok))
        baris["detail"].append({"nama": nama, "kelompok": kelompok,
                               "sumber": sumber, "waktu": waktu})
        if sumber not in baris["sumber"]:
            baris["sumber"].append(sumber)
        if nama not in baris["nama"]:
            baris["nama"].append(nama)
        for k in kelompok:
            label = KELOMPOK.get(k, k)
            if label not in baris["kelompok"]:
                baris["kelompok"].append(label)
    for hari, entri in riwayat_log.items():
        for item in entri:
            ident = str(item.get("id_makanan", ""))
            if ident.startswith("RESEP-"):
                sumber = "Racik dari Bahan"
            elif ident.startswith("MANUAL-"):
                sumber = "Manual"
            else:
                sumber = "Katalog"
            tambah(hari, item["nama_makanan"], komponen_entri(item, peta), sumber)
    for catatan in jurnal:
        for b in catatan["komponen"]:
            tambah(catatan["tanggal"], b["nama"], [b["kategori"]],
                   "Meal Builder", catatan.get("waktu"))
    return hasil


def baris_riwayat(gabungan, tanggal=None):
    """Jika tanggal diberikan, pilih tujuh hari hingga tanggal tersebut."""
    from nutrikos.balance import rentang_mingguan
    rentang = set(rentang_mingguan(tanggal)) if tanggal else None
    return [{"Tanggal": d, "Makanan / minuman": " · ".join(v["nama"]),
             "Kelompok tercatat": " · ".join(v["kelompok"]) or "Belum diketahui",
             "Sumber": " · ".join(v.get("sumber", []))}
            for d, v in sorted(gabungan.items(), reverse=True)
            if rentang is None or d in rentang]


def cakupan_jurnal(jurnal, jurnal_tersedia=True, tanggal=None, mingguan=False):
    """Tentukan apakah catatan Meal Builder ada pada periode yang dipilih."""
    if not jurnal_tersedia:
        return "tidak_tersedia"
    if tanggal is None:
        return "ada_builder" if jurnal else "tanpa_builder"
    if mingguan:
        from nutrikos.balance import rentang_mingguan
        hari = set(rentang_mingguan(tanggal))
    else:
        hari = {tanggal}
    return "ada_builder" if any(c["tanggal"] in hari for c in jurnal) else "tanpa_builder"


def kelompok_periode(gabungan, tanggal=None):
    """Daftar kelompok yang tercatat, bukan ukuran kecukupan atau jumlah konsumsi."""
    from nutrikos.balance import rentang_mingguan
    hari = set(rentang_mingguan(tanggal)) if tanggal else None
    return sorted({k for d, v in gabungan.items() if hari is None or d in hari
                   for k in v["kelompok"]})


def statistik_jurnal(gabungan, tanggal=None):
    """Ringkasan deskriptif dari tanggal dan nama yang tercatat, bukan jumlah asupan."""
    from nutrikos.balance import rentang_mingguan
    periode = set(rentang_mingguan(tanggal)) if tanggal else None
    baris = [v for d, v in gabungan.items() if (periode is None or d in periode) and v.get("nama")]
    return {
        "hari": len(baris),
        "nama": sorted({n for v in baris for n in v["nama"]}, key=str.casefold),
        "kelompok": sorted({k for v in baris for k in v.get("kelompok", [])}),
        "sumber": sorted({k for v in baris for k in v.get("sumber", [])}),
    }


def status_jurnal(gabungan, tanggal, tersedia=True):
    """Status pencatatan tidak menyimpulkan lapar, kenyang, atau kesehatan."""
    if not tersedia:
        label, pesan = "Jurnal belum lengkap", "Sebagian catatan belum bisa dibaca."
    elif gabungan.get(tanggal, {}).get("nama"):
        label, pesan = "Ada catatan makanan", "Catatan tanggal ini tersedia di jurnalmu."
    else:
        label, pesan = "Belum ada catatan", "Kamu bisa membuka jurnal kapan saja."
    return {"state": "idle", "label_status": label, "pesan_utama": pesan, "daftar_tips": [pesan]}


def perjalanan_jurnal(gabungan):
    hari = sorted(d for d, v in gabungan.items() if v.get("nama"))
    return {"hari": len(hari), "awal": hari[0] if hari else None,
            "akhir": hari[-1] if hari else None}


def matriks_mingguan(gabungan, tanggal):
    from nutrikos.balance import rentang_mingguan
    hari = rentang_mingguan(tanggal)
    kelompok = list(dict.fromkeys(KELOMPOK.values()))
    kelompok += sorted({k for d in hari for k in gabungan.get(d, {}).get("kelompok", [])} - set(kelompok))
    rows = [{"Kelompok": k, **{d[5:]: "✓" if k in gabungan.get(d, {}).get("kelompok", []) else "—" for d in hari}}
            for k in kelompok]
    return hari, rows


def filter_riwayat(gabungan, awal, akhir, query="", sumber="Semua"):
    """Pilih item dahulu, lalu rangkum tanggal dari item yang benar-benar cocok."""
    query = query.strip().casefold()
    rows = []
    for d, v in sorted(gabungan.items(), reverse=True):
        if not awal <= d <= akhir:
            continue
        detail = [item for item in v.get("detail", [])
                  if query in item["nama"].casefold()
                  and (sumber == "Semua" or item["sumber"] == sumber)]
        if detail:
            rows.append({"Tanggal": d,
                         "nama": list(dict.fromkeys(item["nama"] for item in detail)),
                         "sumber": list(dict.fromkeys(item["sumber"] for item in detail)),
                         "detail": detail})
    return rows


def detail_riwayat(rows):
    """Satu baris per item tersimpan; waktu yang tidak tersedia tetap tidak diketahui."""
    return [{"Tanggal": row["Tanggal"], "Makanan": item["nama"],
             "Metode input": item["sumber"],
             "Waktu makan": item["waktu"] or "Tidak dicatat",
             "Kelompok": " · ".join(item["kelompok"]) or "Belum diketahui"}
            for row in rows for item in row["detail"]]


def frekuensi_nama(rows):
    counts = {}
    for r in rows:
        for n in set(r["nama"]):
            counts[n] = counts.get(n, 0) + 1
    return [{"Nama pangan": n, "Tanggal tercatat": count} for n, count in
            sorted(counts.items(), key=lambda item: (-item[1], item[0].casefold()))]
