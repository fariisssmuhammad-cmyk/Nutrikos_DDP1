
import json
from pathlib import Path

KATALOG_PATH = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "katalog_bahan.json"
)


def muat_katalog_bahan():
    """Membaca katalog bahan pangan dari file JSON."""
    with open(KATALOG_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def cari_bahan(query):
    """Cari awalan kata; utamakan kecocokan nama di awal, lalu alias."""
    import re

    def token(teks):
        return re.findall(r"\w+", teks.casefold())

    kata_query = token(query)
    if not kata_query:
        return []

    def cocok(kata):
        return all(any(k.startswith(q) for k in kata) for q in kata_query)

    def awal(kata):
        return len(kata) >= len(kata_query) and all(
            k.startswith(q) for k, q in zip(kata, kata_query)
        )

    hasil = []
    for bahan in muat_katalog_bahan():
        nama = token(bahan["nama"])
        alias = [token(a) for a in bahan.get("alias", [])]
        semua = nama + [k for a in alias for k in a]
        if not cocok(semua):
            continue
        if nama == kata_query:
            prioritas = 0
        elif awal(nama):
            prioritas = 1
        elif any(a == kata_query for a in alias):
            prioritas = 2
        elif any(awal(a) for a in alias):
            prioritas = 3
        elif cocok(nama):
            prioritas = 4
        elif any(cocok(a) for a in alias):
            prioritas = 5
        else:
            prioritas = 6
        hasil.append((prioritas, bahan))
    # Sort stabil: urutan katalog dipertahankan bila relevansinya sama.
    hasil.sort(key=lambda pasangan: pasangan[0])
    return [bahan for _, bahan in hasil]
