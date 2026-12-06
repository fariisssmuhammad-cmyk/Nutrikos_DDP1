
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
    """Cari awalan kata dalam nama/alias, bukan potongan di tengah kata."""
    import re

    kata_query = re.findall(r"\w+", query.casefold())
    if not kata_query:
        return []
    hasil = []
    for bahan in muat_katalog_bahan():
        teks = [bahan["nama"], *bahan.get("alias", [])]
        kata_bahan = [kata for t in teks for kata in re.findall(r"\w+", t.casefold())]
        if all(any(kata.startswith(q) for kata in kata_bahan) for q in kata_query):
            hasil.append(bahan)
    return hasil
