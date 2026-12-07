"""Perhitungan perkiraan gizi catatan Meal Builder dari data gizi per 100 gram.

Rumus dasarnya: gizi bahan = nilai per 100 g x (gram / 100). Modul ini tidak
menulis data dan tidak bergantung pada Streamlit, sehingga mudah diuji.
"""
import re
from functools import lru_cache
from typing import Any

KUNCI_GIZI: tuple[str, ...] = ("kalori_kkal", "protein_gram", "karbo_gram", "lemak_gram", "serat_gram")

# Satuan yang bisa diubah ke gram tanpa mengetahui bahannya. Untuk cairan dan sendok
# ini hanya perkiraan (1 ml ~ 1 g); satuan seperti "potong" atau "porsi" tergantung bahan.
GRAM_PER_SATUAN_UMUM: dict[str, float] = {
    "gram": 1.0,
    "gelas": 240.0,
    "cangkir": 240.0,
    "sendok makan": 15.0,
    "sendok teh": 5.0,
}
SATUAN_PERKIRAAN: frozenset[str] = frozenset(GRAM_PER_SATUAN_UMUM) - {"gram"}


def baca_jumlah(teks: str) -> float | None:
    """Membaca angka dari teks seperti '150', '1,5', atau '1/2'; None jika tidak valid."""
    bersih = teks.strip().replace(",", ".")
    try:
        if re.fullmatch(r"\d+\s*/\s*\d+", bersih):
            atas, bawah = (float(x) for x in re.split(r"\s*/\s*", bersih))
            return atas / bawah if bawah else None
        nilai = float(bersih)
    except ValueError:
        return None
    return nilai if nilai > 0 and nilai < 100000 else None


def pecah_takaran(takaran: str | None) -> tuple[float, str] | None:
    """Memecah '2 sendok makan' menjadi (2.0, 'sendok makan'); None jika tidak bisa."""
    if not takaran or not isinstance(takaran, str):
        return None
    cocok = re.fullmatch(r"\s*(\d+(?:[.,]\d+)?(?:\s*/\s*\d+)?)\s+(.+?)\s*", takaran)
    if not cocok:
        return None
    jumlah = baca_jumlah(cocok.group(1))
    return (jumlah, cocok.group(2).strip().casefold()) if jumlah else None


def gram_dari_takaran(takaran: str | None, bahan: dict[str, Any] | None = None) -> tuple[float | None, bool]:
    """Mengubah takaran ke gram. Hasil: (gram atau None, apakah hanya perkiraan umum).

    Jika data bahan punya 'gram_per_satuan' ({'potong': 25}), nilai itu dipakai lebih dulu.
    """
    bagian = pecah_takaran(takaran)
    if bagian is None:
        return None, False
    jumlah, satuan = bagian
    khusus = (bahan or {}).get("gram_per_satuan") or {}
    if isinstance(khusus.get(satuan), (int, float)) and khusus[satuan] > 0:
        return jumlah * float(khusus[satuan]), False
    if satuan in GRAM_PER_SATUAN_UMUM:
        return jumlah * GRAM_PER_SATUAN_UMUM[satuan], satuan in SATUAN_PERKIRAAN
    return None, False


def gizi_dari_gram(bahan: dict[str, Any], gram: float) -> dict[str, float] | None:
    """Gizi untuk sejumlah gram; None jika bahan belum punya data gizi per 100 g."""
    data = bahan.get("gizi_per_100g")
    if not isinstance(data, dict) or gram <= 0:
        return None
    try:
        return {k: float(data[k]) * gram / 100 for k in KUNCI_GIZI}
    except (KeyError, TypeError, ValueError):
        return None


@lru_cache(maxsize=1)
def _peta_bahan_tersimpan() -> dict[str, dict[str, Any]]:
    from nutrikos.meal_builder import muat_katalog_bahan
    return {b["id"]: b for b in muat_katalog_bahan()}


def peta_bahan(katalog: list[dict[str, Any]] | None = None) -> dict[str, dict[str, Any]]:
    """Peta id -> bahan; tanpa argumen memakai katalog bawaan (dibaca sekali)."""
    return {b["id"]: b for b in katalog} if katalog is not None else _peta_bahan_tersimpan()


def hitung_gizi_catatan(komponen: list[dict[str, Any]],
                        peta: dict[str, dict[str, Any]] | None = None) -> dict[str, Any]:
    """Menjumlahkan gizi semua komponen yang takarannya bisa dihitung.

    Komponen yang takarannya kosong, satuannya belum didukung, atau datanya belum ada
    tidak dihitung; statusnya dicatat agar tampilan bisa jujur soal ketidaklengkapan.
    """
    peta = peta if peta is not None else peta_bahan()
    total = dict.fromkeys(KUNCI_GIZI, 0.0)
    detail: list[dict[str, Any]] = []
    ada_perkiraan = ada_estimasi = False
    dihitung = 0
    for item in komponen:
        bahan = peta.get(item.get("id", ""), {})
        baris: dict[str, Any] = {"nama": item.get("nama", ""), "gram": None, "gizi": None, "status": ""}
        gram, perkiraan = gram_dari_takaran(item.get("takaran"), bahan)
        if not item.get("takaran"):
            baris["status"] = "tanpa_takaran"
        elif gram is None:
            baris["status"] = "satuan_belum_didukung"
        else:
            gizi = gizi_dari_gram(bahan, gram)
            if gizi is None:
                baris["status"] = "tanpa_data_gizi"
            else:
                baris.update(gram=gram, gizi=gizi, status="dihitung", perkiraan_satuan=perkiraan)
                for k in KUNCI_GIZI:
                    total[k] += gizi[k]
                dihitung += 1
                ada_perkiraan = ada_perkiraan or perkiraan
                ada_estimasi = ada_estimasi or str(bahan.get("status_gizi", "")).startswith("estimasi")
        detail.append(baris)
    return {"total": total, "detail": detail, "dihitung": dihitung, "jumlah": len(komponen),
            "lengkap": dihitung == len(komponen) and bool(komponen),
            "ada_perkiraan_satuan": ada_perkiraan, "ada_estimasi_data": ada_estimasi}


def teks_ringkas(hasil: dict[str, Any]) -> str:
    """Satu baris ringkasan; menyebut bila sebagian komponen belum terhitung."""
    if not hasil["dihitung"]:
        return "Kalori belum dapat dihitung (isi takaran dalam gram)."
    t = hasil["total"]
    teks = (f'≈ {t["kalori_kkal"]:.0f} kkal · Protein {t["protein_gram"]:.1f} g · '
            f'Karbo {t["karbo_gram"]:.1f} g · Lemak {t["lemak_gram"]:.1f} g')
    if not hasil["lengkap"]:
        teks += f' (baru {hasil["dihitung"]} dari {hasil["jumlah"]} komponen terhitung)'
    return teks


def catatan_kehati_hatian(hasil: dict[str, Any]) -> list[str]:
    """Peringatan singkat agar angka tidak dianggap lebih pasti dari kenyataannya."""
    pesan = ["Angka adalah perkiraan dari data per 100 g; bukan pengganti label kemasan."]
    if hasil["ada_perkiraan_satuan"]:
        pesan.append("Gelas, cangkir, dan sendok memakai konversi umum; gram lebih akurat.")
    if hasil["ada_estimasi_data"]:
        pesan.append("Sebagian bahan memakai nilai estimasi, bukan data TKPI/USDA.")
    return pesan
