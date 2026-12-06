"""Penyimpanan jurnal komponen makanan, terpisah dari log gizi lama."""
from datetime import date
from pathlib import Path
from threading import RLock
from uuid import uuid4

from nutrikos.accounts import account_dir, atomic_json
from nutrikos.storage import baca_json, KesalahanData

_LOCK = RLock()
WAKTU_MAKAN = ("Sarapan", "Makan siang", "Makan malam", "Camilan", "Lainnya")


def lokasi_jurnal(root, akun):
    return account_dir(Path(root), akun) / "meal_builder_journal.json"


def baca_jurnal(root, akun):
    path = lokasi_jurnal(root, akun)
    with _LOCK:
        data = baca_json(path) if path.exists() else []
        if not isinstance(data, list):
            raise KesalahanData("Format jurnal tidak valid; file tidak ditimpa.")
        ids = set()
        for catatan in data:
            try:
                if not isinstance(catatan, dict):
                    raise ValueError()
                ident = catatan["id"]
                if not isinstance(ident, str) or not ident or ident in ids:
                    raise ValueError()
                ids.add(ident)
                if date.fromisoformat(catatan["tanggal"]).isoformat() != catatan["tanggal"]:
                    raise ValueError()
                if catatan["waktu"] not in WAKTU_MAKAN:
                    raise ValueError()
                items = catatan["komponen"]
                if not isinstance(items, list) or not items:
                    raise ValueError()
                for item in items:
                    if not isinstance(item, dict) or not all(isinstance(item.get(k), str) and item[k].strip() for k in ("id", "nama", "kategori")):
                        raise ValueError()
                    if item.get("takaran") is not None and not isinstance(item["takaran"], str):
                        raise ValueError()
            except (KeyError, ValueError, TypeError) as exc:
                raise KesalahanData("Isi jurnal tidak valid; file tidak ditimpa.") from exc
        return data


def simpan_catatan(root, akun, tanggal, waktu, komponen):
    if date.fromisoformat(tanggal).isoformat() != tanggal or waktu not in WAKTU_MAKAN:
        raise ValueError("Tanggal atau waktu makan tidak valid.")
    if not komponen:
        raise ValueError("Pilih setidaknya satu komponen makanan.")
    items = []
    for bahan in komponen:
        item = {k: bahan[k].strip() for k in ("id", "nama", "kategori")}
        if not all(item.values()):
            raise ValueError("Data bahan tidak lengkap.")
        takaran = bahan.get("takaran")
        if takaran is not None:
            if not isinstance(takaran, str) or len(takaran) > 100:
                raise ValueError("Catatan takaran tidak valid.")
            takaran = takaran.strip() or None
        item["takaran"] = takaran
        items.append(item)
    catatan = {"id": uuid4().hex, "tanggal": tanggal, "waktu": waktu, "komponen": items}
    with _LOCK:
        data = baca_jurnal(root, akun)
        data.append(catatan)
        atomic_json(lokasi_jurnal(root, akun), data)
    return catatan


def hapus_catatan(root, akun, ident):
    with _LOCK:
        data = baca_jurnal(root, akun)
        hasil = [c for c in data if c["id"] != ident]
        if len(hasil) != len(data):
            atomic_json(lokasi_jurnal(root, akun), hasil)
