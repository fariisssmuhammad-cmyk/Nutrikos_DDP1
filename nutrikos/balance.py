"""Evaluasi Isi Piringku, penyeimbang gizi mingguan, dan logika status maskot."""

from datetime import date, timedelta
from typing import Any

from nutrikos.core import TARGET_SERAT_HARIAN, buat_entri, evaluasi_kalori, total_asupan
from nutrikos.validation import KOMPONEN_ISI_PIRINGKU, normalize_isi_piringku_components

KATA_KUNCI_4S5S: dict[str, tuple[str, ...]] = {
    "Makanan Pokok": ("nasi", "roti", "mie", "bubur", "oat", "kentang", "lontong", "singkong"),
    "Lauk-Pauk": ("ayam", "telur", "lele", "tempe", "tahu", "ikan", "daging", "sapi", "udang"),
    "Sayuran": ("sayur", "bayam", "kangkung", "capcay", "pecel sayur", "gado-gado", "sawi", "brokoli", "sop"),
    "Buah-buahan": ("pisang", "pepaya", "apel", "jeruk", "buah", "mangga", "semangka", "melon"),
    "Susu": ("susu", "yogurt", "yoghurt"),
}


def peta_katalog(katalog: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Memetakan ID makanan ke definisi katalog agar pencarian atribut berlangsung cepat."""
    return {item["id_makanan"]: item for item in katalog}


def komponen_entri(
    entri: dict[str, Any],
    katalog_map: dict[str, dict[str, Any]] | None = None,
) -> list[str]:
    """Menentukan komponen Isi Piringku dari snapshot, katalog, atau nama makanan."""
    asal = (katalog_map or {}).get(entri.get("id_makanan"), {})
    for record in (entri, asal):
        for key in ("komponen_isi_piringku", "komponen_4s5s"):
            if isinstance(record.get(key), list):
                return normalize_isi_piringku_components(record[key])
    nama = str(entri.get("nama_makanan", "")).lower()
    if "kopi susu" in nama:
        return []
    hasil: list[str] = []
    for komponen, kata_kunci in KATA_KUNCI_4S5S.items():
        if any(kata in nama for kata in kata_kunci):
            hasil.append(komponen)
    return normalize_isi_piringku_components(hasil)


def tag_pola_entri(
    entri: dict[str, Any],
    katalog_map: dict[str, dict[str, Any]] | None = None,
) -> list[str]:
    """Mengambil label pola makan (kaya serat, gorengan, manis, instan) untuk evaluasi mingguan."""
    if "tag_pola" in entri and isinstance(entri["tag_pola"], list):
        return list(entri["tag_pola"])
    asal = (katalog_map or {}).get(entri.get("id_makanan", ""))
    if asal and "tag_pola" in asal:
        return list(asal["tag_pola"])
    nama = str(entri.get("nama_makanan", "")).lower()
    porsi = max(float(entri.get("porsi", 1.0)), 0.1)
    lemak_per_porsi = float(entri.get("lemak_gram", 0.0)) / porsi
    serat_per_porsi = float(entri.get("serat_gram", 0.0)) / porsi
    hasil: list[str] = []
    if any(k in nama for k in ("goreng", "geprek", "krispi", "lele", "dadar")) or lemak_per_porsi >= 16.0:
        hasil.append("gorengan_lemak")
    if "instan" in nama:
        hasil.append("olahan_instan")
    if any(k in nama for k in ("manis", "boba", "sirup", "kopi susu")):
        hasil.append("minuman_manis")
    if serat_per_porsi >= 3.0 or any(k in nama for k in ("sayur", "bayam", "kangkung", "capcay", "buah", "pisang", "pepaya")):
        hasil.append("kaya_serat")
    return hasil


def serat_entri(
    entri: dict[str, Any],
    katalog_map: dict[str, dict[str, Any]] | None = None,
) -> float:
    """Mengambil total gram serat pada entri log atau memperkirakannya dari katalog."""
    if "serat_gram" in entri:
        return float(entri["serat_gram"])
    asal = (katalog_map or {}).get(entri.get("id_makanan", ""))
    if asal and "serat_gram" in asal:
        return float(asal["serat_gram"]) * float(entri.get("porsi", 1.0))
    return 0.0


def evaluasi_4s5s_harian(
    entri_harian: list[dict[str, Any]],
    katalog: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Mengevaluasi kelengkapan empat komponen Isi Piringku dan serat pada satu hari."""
    katalog_map = peta_katalog(katalog or [])
    porsi_komponen: dict[str, float] = dict.fromkeys(KOMPONEN_ISI_PIRINGKU, 0.0)
    total_serat = 0.0
    for item in entri_harian:
        porsi = float(item.get("porsi", 1.0))
        for komp in komponen_entri(item, katalog_map):
            porsi_komponen[komp] += porsi
        total_serat += serat_entri(item, katalog_map)
    status_komponen = {komp: porsi_komponen[komp] > 0 for komp in KOMPONEN_ISI_PIRINGKU}
    terpenuhi = [komp for komp in KOMPONEN_ISI_PIRINGKU if status_komponen[komp]]
    belum_terpenuhi = [komp for komp in KOMPONEN_ISI_PIRINGKU if not status_komponen[komp]]
    jumlah = len(terpenuhi)
    return {
        "status_komponen": status_komponen,
        "porsi_komponen": porsi_komponen,
        "terpenuhi": terpenuhi,
        "belum_terpenuhi": belum_terpenuhi,
        "jumlah_terpenuhi": jumlah,
        "skor_persen": jumlah / len(KOMPONEN_ISI_PIRINGKU) * 100.0,
        "total_serat_gram": total_serat,
        "target_serat_gram": TARGET_SERAT_HARIAN,
        "persen_serat": total_serat / TARGET_SERAT_HARIAN * 100.0,
    }


def rentang_mingguan(tanggal_acuan: str, jumlah_hari: int = 7) -> list[str]:
    """Menghasilkan daftar tanggal berurutan YYYY-MM-DD mundur sejumlah hari hingga tanggal acuan."""
    if jumlah_hari < 1:
        raise ValueError("Jumlah hari rentang mingguan minimal 1.")
    akhir = date.fromisoformat(tanggal_acuan)
    mulai = akhir - timedelta(days=jumlah_hari - 1)
    return [(mulai + timedelta(days=selisih)).isoformat() for selisih in range(jumlah_hari)]


def analisis_mingguan(
    riwayat_log: dict[str, list[dict[str, Any]]],
    tanggal_acuan: str,
    target_harian: dict[str, float],
    katalog: list[dict[str, Any]],
) -> dict[str, Any]:
    """Menganalisis konsumsi 7 hari terakhir, mendeteksi makanan berlebih, dan menyusun menu penyeimbang besok."""
    katalog_map = peta_katalog(katalog)
    daftar_tanggal = rentang_mingguan(tanggal_acuan, 7)
    rekap_menu: dict[str, dict[str, Any]] = {}
    porsi_4s5s: dict[str, float] = dict.fromkeys(KOMPONEN_ISI_PIRINGKU, 0.0)
    hari_4s5s: dict[str, int] = dict.fromkeys(KOMPONEN_ISI_PIRINGKU, 0)
    porsi_pola: dict[str, float] = {
        "gorengan_lemak": 0.0,
        "olahan_instan": 0.0,
        "minuman_manis": 0.0,
        "kaya_serat": 0.0,
    }
    contoh_pola: dict[str, list[str]] = {k: [] for k in porsi_pola}

    hari_aktif = 0
    akumulasi = {"kalori_kkal": 0.0, "protein_gram": 0.0, "karbo_gram": 0.0, "lemak_gram": 0.0, "serat_gram": 0.0}

    for tgl in daftar_tanggal:
        entri_hari = riwayat_log.get(tgl, [])
        if not entri_hari:
            continue
        hari_aktif += 1
        total_hari = total_asupan(entri_hari)
        eval_hari = evaluasi_4s5s_harian(entri_hari, katalog)
        akumulasi["kalori_kkal"] += total_hari["kalori_kkal"]
        akumulasi["protein_gram"] += total_hari["protein_gram"]
        akumulasi["karbo_gram"] += total_hari["karbo_gram"]
        akumulasi["lemak_gram"] += total_hari["lemak_gram"]
        akumulasi["serat_gram"] += eval_hari["total_serat_gram"]

        for komp in KOMPONEN_ISI_PIRINGKU:
            porsi_4s5s[komp] += eval_hari["porsi_komponen"][komp]
            if eval_hari["status_komponen"][komp]:
                hari_4s5s[komp] += 1

        hari_menu_terlihat: set[str] = set()
        for item in entri_hari:
            kunci_menu = str(item["nama_makanan"])
            porsi = float(item["porsi"])
            komp_item = komponen_entri(item, katalog_map)
            pola_item = tag_pola_entri(item, katalog_map)
            serat_item = serat_entri(item, katalog_map)

            if kunci_menu not in rekap_menu:
                rekap_menu[kunci_menu] = {
                    "id_makanan": item["id_makanan"],
                    "nama_makanan": kunci_menu,
                    "total_porsi": 0.0,
                    "jumlah_hari": 0,
                    "total_kalori": 0.0,
                    "total_protein": 0.0,
                    "total_lemak": 0.0,
                    "total_serat": 0.0,
                    "komponen_4s5s": komp_item,
                    "tag_pola": pola_item,
                }
            rekap_menu[kunci_menu]["total_porsi"] += porsi
            rekap_menu[kunci_menu]["total_kalori"] += float(item["kalori_kkal"])
            rekap_menu[kunci_menu]["total_protein"] += float(item["protein_gram"])
            rekap_menu[kunci_menu]["total_lemak"] += float(item["lemak_gram"])
            rekap_menu[kunci_menu]["total_serat"] += serat_item
            if kunci_menu not in hari_menu_terlihat:
                rekap_menu[kunci_menu]["jumlah_hari"] += 1
                hari_menu_terlihat.add(kunci_menu)

            for tag in pola_item:
                if tag in porsi_pola:
                    porsi_pola[tag] += porsi
                    if kunci_menu not in contoh_pola[tag]:
                        contoh_pola[tag].append(kunci_menu)

    pembagi = max(hari_aktif, 1)
    rata_harian = {k: nilai / pembagi for k, nilai in akumulasi.items()}
    frekuensi_makanan = sorted(
        rekap_menu.values(),
        key=lambda m: (m["total_porsi"], m["total_kalori"]),
        reverse=True,
    )

    perlu_dikurangi: list[dict[str, Any]] = []
    if porsi_pola["gorengan_lemak"] >= 2.5 or (
        porsi_pola["gorengan_lemak"] >= 1.5 and porsi_4s5s["Sayuran"] < 1.0
    ):
        perlu_dikurangi.append({
            "kategori_masalah": "Lauk Digoreng & Menu Tinggi Lemak",
            "contoh_menu": ", ".join(contoh_pola["gorengan_lemak"][:3]),
            "total_porsi": porsi_pola["gorengan_lemak"],
            "alasan": "Konsumsi ayam/lauk goreng cukup dominan minggu ini sementara serat masih minim.",
            "saran_pengganti": "Seimbangkan besok dengan sayur berkuah/rebus, lalapan porsi penuh, atau lauk kukus/rebus.",
        })
    if porsi_pola["olahan_instan"] >= 2.0:
        perlu_dikurangi.append({
            "kategori_masalah": "Mie Instan & Karbohidrat Olahan",
            "contoh_menu": ", ".join(contoh_pola["olahan_instan"][:3]),
            "total_porsi": porsi_pola["olahan_instan"],
            "alasan": "Mie instan tinggi lemak jenuh/natrium dan rendah serat alami.",
            "saran_pengganti": "Ganti dengan nasi secukupnya + sayur bening/capcay atau oatmeal buah.",
        })
    if porsi_pola["minuman_manis"] >= 2.0:
        perlu_dikurangi.append({
            "kategori_masalah": "Minuman Manis Bergula",
            "contoh_menu": ", ".join(contoh_pola["minuman_manis"][:3]),
            "total_porsi": porsi_pola["minuman_manis"],
            "alasan": "Menambah kalori gula sederhana tanpa kontribusi serat maupun protein.",
            "saran_pengganti": "Utamakan air putih, susu UHT rendah lemak, atau buah potong segar.",
        })
    if hari_aktif > 0 and rata_harian["lemak_gram"] > 1.15 * target_harian["target_lemak_g"]:
        perlu_dikurangi.append({
            "kategori_masalah": "Rata-rata Lemak Harian Melebihi Target",
            "contoh_menu": f"{rata_harian['lemak_gram']:.1f} g/hari (target {target_harian['target_lemak_g']:.1f} g)",
            "total_porsi": rata_harian["lemak_gram"],
            "alasan": "Rata-rata asupan lemak tercatat di atas 115% target model.",
            "saran_pengganti": "Kurangi gorengan/santan dan perbanyak sayur serta buah tinggi serat.",
        })

    # Deteksi kebutuhan penyeimbang besok berbasis Isi Piringku & serat
    dominan_lauk_pokok = (porsi_4s5s["Lauk-Pauk"] + porsi_4s5s["Makanan Pokok"]) > 0
    kurang_sayur_mingguan = (
        porsi_4s5s["Sayuran"] < max(1.0, 0.5 * porsi_4s5s["Lauk-Pauk"])
        or hari_4s5s["Sayuran"] < max(1, (hari_aktif + 1) // 2)
    )
    serat_rendah = hari_aktif > 0 and rata_harian["serat_gram"] < 0.65 * TARGET_SERAT_HARIAN
    mode_wajib_serat_besok = bool(
        hari_aktif > 0 and (
            (dominan_lauk_pokok and kurang_sayur_mingguan)
            or serat_rendah
            or porsi_pola["gorengan_lemak"] >= 2.5
        )
    )

    komponen_kurang = [
        komp for komp in KOMPONEN_ISI_PIRINGKU
        if hari_aktif > 0 and hari_4s5s[komp] < max(1, (hari_aktif + 1) // 2)
    ]
    if not komponen_kurang and hari_aktif == 0:
        komponen_kurang = list(KOMPONEN_ISI_PIRINGKU)

    menu_penyeimbang_besok: list[dict[str, Any]] = []
    id_dibatasi_besok: list[str] = []
    for item in katalog:
        pola = item.get("tag_pola", [])
        komp = komponen_entri(item)
        serat = float(item.get("serat_gram", 0.0))
        if any(t in pola for t in ("gorengan_lemak", "olahan_instan", "minuman_manis")):
            id_dibatasi_besok.append(item["id_makanan"])
            continue
        if mode_wajib_serat_besok:
            if "Sayuran" in komp or "Buah-buahan" in komp or serat >= 3.0:
                menu_penyeimbang_besok.append(item)
        else:
            if any(k in komp for k in komponen_kurang) or "kaya_serat" in pola:
                menu_penyeimbang_besok.append(item)

    menu_penyeimbang_besok.sort(
        key=lambda m: (
            "Sayuran" in komponen_entri(m),
            float(m.get("serat_gram", 0.0)),
            float(m.get("protein_gram", 0.0)),
        ),
        reverse=True,
    )

    if hari_aktif == 0:
        fokus_besok = "Mulai Catat Menu Isi Piringku"
        aturan_besok = (
            "Belum ada catatan dalam 7 hari terakhir. Pilih menu harian atau ceklis makanan minggu ini "
            "agar Si Ceplok dapat menyusun penyeimbang gizi untuk besok."
        )
        skor_mingguan = 0.0
    elif mode_wajib_serat_besok:
        menu_dominan = frekuensi_makanan[0]["nama_makanan"] if frekuensi_makanan else "lauk/karbohidrat"
        fokus_besok = "Wajib Penyeimbang Kaya Serat (Sayur & Buah)"
        aturan_besok = (
            f"Minggu ini konsumsi didominasi oleh **{menu_dominan}** dan sejenisnya, sementara asupan sayur/serat "
            f"masih rendah ({rata_harian['serat_gram']:.1f} g/hari). Untuk penyeimbangan gizi besok, prioritaskan "
            "makanan kaya serat seperti **Sayuran & Buah-buahan** serta tunda dulu gorengan/mie/minuman manis!"
        )
        skor_4s5s = sum(min(hari_4s5s[k] / max(hari_aktif, 1), 1.0) for k in KOMPONEN_ISI_PIRINGKU) / len(KOMPONEN_ISI_PIRINGKU) * 60.0
        skor_serat = min(rata_harian["serat_gram"] / TARGET_SERAT_HARIAN, 1.0) * 40.0
        penalti = min(len(perlu_dikurangi) * 7.0, 25.0)
        skor_mingguan = max(0.0, min(100.0, skor_4s5s + skor_serat - penalti))
    else:
        fokus_besok = "Pertahankan Variasi Isi Piringku"
        kurang_teks = ", ".join(komponen_kurang) if komponen_kurang else "seluruh komponen sudah cukup merata"
        aturan_besok = (
            f"Keseimbangan serat mingguan sudah cukup baik ({rata_harian['serat_gram']:.1f} g/hari). "
            f"Untuk besok, lengkapi variasi komponen: **{kurang_teks}**."
        )
        skor_4s5s = sum(min(hari_4s5s[k] / max(hari_aktif, 1), 1.0) for k in KOMPONEN_ISI_PIRINGKU) / len(KOMPONEN_ISI_PIRINGKU) * 60.0
        skor_serat = min(rata_harian["serat_gram"] / TARGET_SERAT_HARIAN, 1.0) * 40.0
        penalti = min(len(perlu_dikurangi) * 5.0, 20.0)
        skor_mingguan = max(0.0, min(100.0, skor_4s5s + skor_serat - penalti))

    return {
        "tanggal_mulai": daftar_tanggal[0],
        "tanggal_akhir": daftar_tanggal[-1],
        "daftar_tanggal": daftar_tanggal,
        "hari_aktif": hari_aktif,
        "rata_harian": rata_harian,
        "frekuensi_makanan": frekuensi_makanan,
        "porsi_4s5s": porsi_4s5s,
        "hari_4s5s": hari_4s5s,
        "porsi_pola": porsi_pola,
        "makanan_perlu_dikurangi": perlu_dikurangi,
        "mode_wajib_serat_besok": mode_wajib_serat_besok,
        "komponen_kurang_mingguan": komponen_kurang,
        "menu_penyeimbang_besok": menu_penyeimbang_besok,
        "id_dibatasi_besok": id_dibatasi_besok,
        "fokus_besok": fokus_besok,
        "aturan_besok": aturan_besok,
        "skor_mingguan": skor_mingguan,
    }


def sapaan_waktu_wib(jam_wib: int) -> str:
    """Menghasilkan sapaan ramah sesuai jam waktu lokal pengguna (0–23)."""
    jam = jam_wib % 24
    if 5 <= jam <= 10:
        return "Selamat pagi"
    if 11 <= jam <= 14:
        return "Selamat siang"
    if 15 <= jam <= 18:
        return "Selamat sore"
    return "Selamat malam"


def status_maskot_ceplok(
    entri_harian: list[dict[str, Any]],
    target_harian: dict[str, float],
    evaluasi_4s5s: dict[str, Any],
    mingguan: dict[str, Any],
    jam_wib: int = 12,
) -> dict[str, Any]:
    """Menentukan ekspresi maskot Telur Ceplok (idle/happy/hungry/warning) dan pesan pengingatnya."""
    sapaan = sapaan_waktu_wib(jam_wib)
    total = total_asupan(entri_harian)
    kalori = total["kalori_kkal"]
    target_kal = target_harian["target_kalori"]
    eval_kal = evaluasi_kalori(kalori, target_kal)
    status_kal = str(eval_kal["status"])
    komponen_kosong = evaluasi_4s5s["belum_terpenuhi"]
    jumlah_4s5s = int(evaluasi_4s5s["jumlah_terpenuhi"])
    ada_sayur_atau_buah = (
        evaluasi_4s5s["status_komponen"]["Sayuran"]
        or evaluasi_4s5s["status_komponen"]["Buah-buahan"]
    )

    # Aturan penentuan 4 state ekspresi sesuai spesifikasi PDF Maskot Telur Ceplok
    if not entri_harian or kalori == 0:
        state = "hungry"
        label_status = "Lapar · Belum Ada Asupan"
        if mingguan["mode_wajib_serat_besok"]:
            pesan_utama = (
                f"{sapaan}! Perut Si Ceplok masih keroncongan nih~ Karena minggu ini kamu sudah sering makan "
                "lauk/ayam, yuk awali makan hari ini dengan menu kaya serat seperti sayur & buah!"
            )
        else:
            pesan_utama = (
                f"{sapaan}! Belum ada makanan tercatat hari ini~ Yuk isi energimu dengan menu Isi Piringku "
                "biar kuat fokus kuliah!"
            )
    elif status_kal == "Defisit Terlalu Ekstrem":
        state = "hungry"
        label_status = "Energi Masih Kurang"
        kurang_komp = ", ".join(komponen_kosong[:2]) if komponen_kosong else "porsi seimbang"
        pesan_utama = (
            f"{sapaan}! Kalorimu baru {eval_kal['persentase']:.0f}% dari target harian~ "
            f"Tambahkan {kurang_komp} supaya nggak gampang lemas pas nugas ya!"
        )
    elif (
        status_kal == "Surplus Berlebih"
        or not ada_sayur_atau_buah
        or (mingguan["mode_wajib_serat_besok"] and not evaluasi_4s5s["status_komponen"]["Sayuran"])
    ):
        state = "warning"
        if status_kal == "Surplus Berlebih":
            label_status = "Aduh · Kalori Berlebih!"
            pesan_utama = (
                f"Waduh, kalorimu sudah {eval_kal['persentase']:.0f}% dari target harian! "
                "Rem dulu camilan gorengan/minuman manisnya ya, besok seimbangkan dengan sayur kaya serat!"
            )
        elif mingguan["mode_wajib_serat_besok"] and not evaluasi_4s5s["status_komponen"]["Sayuran"]:
            label_status = "Wajib Tambah Sayur/Serat!"
            pesan_utama = (
                "Minggu ini kamu sudah banyak makan lauk/ayam, tapi hari ini belum ada Sayuran! "
                "Yuk tambahkan sayur bening, capcay, atau gado-gado sebagai penyeimbang gizi!"
            )
        else:
            label_status = "Kurang Sayur / Buah!"
            pesan_utama = (
                f"{sapaan}! Makanan pokok/lauk sudah masuk, tapi Sayur & Buah masih kosong hari ini. "
                "Jangan lupa tambah sayur atau buah kaya serat ya!"
            )
    elif status_kal == "Target Tercapai Ideal" and jumlah_4s5s >= 4 and ada_sayur_atau_buah:
        state = "happy"
        label_status = "Mantap · Gizi Seimbang!"
        pesan_utama = (
            f"Yeay! Kalori harian pas ({eval_kal['persentase']:.0f}%) dan {jumlah_4s5s}/4 komponen "
            "Isi Piringku sudah terpenuhi! Pertahankan pola makan anak kos sehat ini ya!"
        )
    else:
        state = "idle"
        label_status = f"Isi Piringku: {jumlah_4s5s}/4 Terpenuhi"
        if komponen_kosong:
            pesan_utama = (
                f"{sapaan}! Asupanmu sudah di jalur yang oke ({eval_kal['persentase']:.0f}% target). "
                f"Tinggal lengkapi {', '.join(komponen_kosong[:2])} biar Isi Piringku makin komplit!"
            )
        else:
            pesan_utama = (
                f"{sapaan}! Seluruh 4 komponen Isi Piringku sudah ada hari ini! "
                "Tinggal sesuaikan porsi kalori dengan target harianmu ya."
            )

    tips: list[str] = [pesan_utama]
    if komponen_kosong:
        tips.append(
            f"Komponen Isi Piringku yang masih kosong hari ini: {', '.join(komponen_kosong)}. Yuk lengkapi!"
        )
    if mingguan["mode_wajib_serat_besok"]:
        rekom = [m["nama_makanan"] for m in mingguan["menu_penyeimbang_besok"][:3]]
        if rekom:
            tips.append(
                f"Rekomendasi penyeimbang besok dari Si Ceplok: coba {', '.join(rekom)} yang kaya serat!"
            )
    if mingguan["makanan_perlu_dikurangi"]:
        masalah = mingguan["makanan_perlu_dikurangi"][0]
        tips.append(f"Evaluasi mingguan: kurangi {masalah['kategori_masalah'].lower()}. {masalah['saran_pengganti']}")

    tips.extend([
        "Tips Anak Kos #1: Kalau kemarin habis makan Ayam Geprek/Gorengan, hari ini wajib pesan sayur bening atau capcay di warteg!",
        "Tips Anak Kos #2: Dalam Isi Piringku, susu termasuk kelompok lauk-pauk sumber protein. Kamu juga bisa memilih tahu, tempe, atau telur.",
        "Tips Anak Kos #3: Ganti es teh manis dengan air putih dingin saat makan siang bisa menghemat ~100 kkal gula kosong setiap hari.",
        "Tips Anak Kos #4: Tempe & telur rebus adalah sahabat dompet mahasiswa: tinggi protein dan bikin kenyang lebih lama saat koding DDP1!",
        "Tips Anak Kos #5: Kalau terpaksa makan mie instan, kurangi setengah bumbunya dan wajib tambahkan sawi hijau + telur rebus!",
        "Tips Anak Kos #6: Serat dari sayur & buah (~25 g/hari) bantu pencernaan lancar dan bikin energimu stabil seharian di kampus.",
    ])

    return {
        "state": state,
        "label_status": label_status,
        "pesan_utama": pesan_utama,
        "daftar_tips": tips,
        "jumlah_4s5s": jumlah_4s5s,
        "persen_kalori": float(eval_kal["persentase"]),
        "serat_gram": float(evaluasi_4s5s["total_serat_gram"]),
    }


def buat_contoh_mingguan(
    tanggal_acuan: str,
    katalog: list[dict[str, Any]],
) -> dict[str, list[dict[str, Any]]]:
    """Menyusun skenario contoh 6 hari anak kos (dominan ayam/gorengan, minim sayur) untuk simulasi penyeimbang."""
    katalog_map = peta_katalog(katalog)
    tanggal_7 = rentang_mingguan(tanggal_acuan, 7)
    pola_harian: list[list[tuple[str, float]]] = [
        [("MKN-001", 1.0), ("MKN-007", 1.0), ("MKN-006", 1.0)],
        [("MKN-003", 1.0), ("MKN-027", 1.0), ("MKN-017", 1.0)],
        [("MKN-001", 1.0), ("MKN-002", 1.0), ("MKN-007", 1.0)],
        [("MKN-005", 1.0), ("MKN-003", 1.0)],
        [("MKN-001", 1.0), ("MKN-027", 1.0), ("MKN-017", 1.0)],
        [("MKN-002", 1.0), ("MKN-007", 1.0)],
    ]
    hasil: dict[str, list[dict[str, Any]]] = {}
    # Isi 6 hari pertama (kemarin lusa hingga hari ini) agar langsung terlihat efek penyeimbang.
    for indeks, pasangan_menu in enumerate(pola_harian):
        tgl = tanggal_7[indeks + 1]
        daftar_entri: list[dict[str, Any]] = []
        for id_mkn, porsi in pasangan_menu:
            if id_mkn in katalog_map:
                daftar_entri.append(buat_entri(katalog_map[id_mkn], porsi))
        hasil[tgl] = daftar_entri
    return hasil
