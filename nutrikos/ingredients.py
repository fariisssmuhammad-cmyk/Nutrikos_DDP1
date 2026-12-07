"""Katalog bahan luring dan perhitungan satu hidangan berdasarkan berat bahan."""

import json
from pathlib import Path
from uuid import uuid4

from nutrikos.core import buat_entri
from nutrikos.validation import angka, normalize_isi_piringku_components

DATASET = Path(__file__).resolve().parents[1] / "data" / "ingredients.json"
NUTRIENTS = {
    "kalori_kkal": "kkal_per_100g",
    "protein_gram": "protein_g",
    "karbo_gram": "karbo_g",
    "lemak_gram": "lemak_g",
    "serat_gram": "serat_g",
}


def load_ingredients():
    """Baca katalog lokal dengan ID stabil sebagai kunci pilihan bahan."""
    with DATASET.open(encoding="utf-8") as source:
        return {item["id"]: item for item in json.load(source)}


def ingredient_totals(catalog, weights):
    totals = dict.fromkeys(NUTRIENTS, 0.0)
    for ingredient_id, grams in weights.items():
        factor = angka(grams, "Berat bahan", positif=True) / 100
        for key, source in NUTRIENTS.items():
            totals[key] += catalog[ingredient_id][source] * factor
    return totals


def build_meal(name, catalog, weights):
    """Simpan resep per satu porsi agar perubahan porsi tetap dapat ditelusuri."""
    if not weights:
        raise ValueError("Pilih setidaknya satu bahan.")
    components = [catalog[key]["komponen_isi_piringku"] for key in weights]
    entry = buat_entri({
        "id_makanan": "RESEP-" + uuid4().hex,
        "nama_makanan": name.strip(),
        "kategori": "Racikan bahan",
        **ingredient_totals(catalog, weights),
        "komponen_isi_piringku": normalize_isi_piringku_components(components),
    }, 1)
    entry["bahan_per_porsi"] = [
        {"id": key, "nama": catalog[key]["nama"], "gram": grams}
        for key, grams in weights.items()
    ]
    return entry
