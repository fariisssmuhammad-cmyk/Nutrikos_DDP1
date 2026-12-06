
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
    """Mencari bahan pangan berdasarkan nama dan alias."""
    katalog = muat_katalog_bahan()
    query = query.strip().lower()

    hasil = []

    if not query:
        return hasil

    for bahan in katalog:
        nama = bahan["nama"].lower()
        alias = bahan.get("alias", [])

        if query in nama or any(
            query in kata.lower() for kata in alias
        ):
            hasil.append(bahan)

    return hasil
