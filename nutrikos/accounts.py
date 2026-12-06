"""Akun dan media lokal; kontrak penyimpanan sains gizi tetap terpisah."""

import hashlib
import hmac
import io
import json
import os
import re
import secrets
import tempfile
from datetime import date
from pathlib import Path
from threading import RLock
from uuid import uuid4

from PIL import Image, ImageOps, UnidentifiedImageError

from nutrikos.storage import KesalahanData, baca_json

# Pertahankan lock jika modul lama dimuat ulang oleh entrypoint Streamlit.
_LOCK = globals().get("_LOCK") or RLock()
_ITERATIONS = 600_000
DEMO_IDENTITY_VERSION = 1


def atomic_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                         suffix=".tmp", delete=False) as stream:
            temporary = Path(stream.name)
            json.dump(data, stream, ensure_ascii=False, indent=2, allow_nan=False)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if temporary and temporary.exists():
            temporary.unlink()


def users(root: Path) -> dict:
    with _LOCK:
        path = root / "users.json"
        data = baca_json(path) if path.exists() else {}
        if not isinstance(data, dict) or any(not isinstance(v, dict) for v in data.values()):
            raise KesalahanData("Format daftar akun tidak valid; file tidak ditimpa.")
        changed = False
        for account in data.values():
            if account.get("demo") is True and "faris" in str(account.get("name", "")).casefold():
                account["name"] = "NUTLOR"
                changed = True
        if changed:
            atomic_json(path, data)
        return data


def account_dir(root: Path, account: dict) -> Path:
    identifier = account["id"]
    if not isinstance(identifier, str) or not re.fullmatch(r"[a-f0-9]{32}", identifier):
        raise KesalahanData("ID akun tidak valid.")
    return root / "accounts" / identifier


def _public(account: dict) -> dict:
    result = {k: account[k] for k in ("id", "name", "username", "demo")}
    result["avatar"] = result["avatar_path"] = account.get("avatar_path", account.get("avatar", ""))
    return result


def _active_sessions(root: Path) -> dict[str, str]:
    path = root / "active_sessions.json"
    records = baca_json(path) if path.exists() else {}
    if not isinstance(records, dict) or any(
        not isinstance(token, str) or not isinstance(username, str)
        for token, username in records.items()
    ):
        raise KesalahanData("Format sesi login tidak valid; file tidak ditimpa.")
    return records


def create_session_token(root: Path, account: dict) -> str:
    """Buat token hanya setelah pemanggil berhasil mengautentikasi akun."""
    with _LOCK:
        stored = users(root).get(account["username"])
        if not stored or stored.get("id") != account.get("id"):
            raise KesalahanData("Akun sesi tidak ditemukan.")
        records = _active_sessions(root)
        token = secrets.token_urlsafe(24)
        while token in records:
            token = secrets.token_urlsafe(24)
        records[token] = account["username"]
        atomic_json(root / "active_sessions.json", records)
        return token


def resolve_session_token(root: Path, token: str) -> dict | None:
    """Pulihkan identitas publik dari token terdaftar, tanpa mengekspos password."""
    if not isinstance(token, str) or not re.fullmatch(r"[A-Za-z0-9_-]{32}", token):
        return None
    with _LOCK:
        username = _active_sessions(root).get(token)
        if not username:
            return None
        account = users(root).get(username)
        if not account:
            return None
        account_dir(root, account)
        return _public(account)


def revoke_session_token(root: Path, token: str) -> None:
    """Cabut satu sesi secara idempoten; sesi akun lain tetap berlaku."""
    if not isinstance(token, str) or not token:
        return
    with _LOCK:
        records = _active_sessions(root)
        if token in records:
            del records[token]
            atomic_json(root / "active_sessions.json", records)


def register(root: Path, name: str, username: str, password: str, avatar: bytes | None = None) -> dict:
    username = username.strip().lower()
    if not re.fullmatch(r"[a-z0-9_]{3,32}", username) or username == "demo_faris":
        raise ValueError("Username harus tersedia dan berisi 3–32 huruf, angka, atau garis bawah.")
    if not 1 <= len(name.strip()) <= 80:
        raise ValueError("Nama lengkap harus berisi 1–80 karakter.")
    if not 8 <= len(password) <= 256:
        raise ValueError("Password harus berisi 8–256 karakter.")
    with _LOCK:
        records = users(root)
        if username in records:
            raise ValueError("Username sudah digunakan.")
        salt = secrets.token_hex(16)
        account = {"id": uuid4().hex, "name": name.strip(), "username": username,
                   "salt": salt, "password_hash": hashlib.pbkdf2_hmac(
                       "sha256", password.encode(), bytes.fromhex(salt), _ITERATIONS).hex(),
                   "iterations": _ITERATIONS, "avatar": "", "demo": False}
        if avatar:
            account["avatar"] = save_image(root, account, avatar, "avatars")
        records[username] = account
        try:
            atomic_json(root / "users.json", records)
        except OSError:
            if account["avatar"]:
                media_path(root, account, account["avatar"], "avatars").unlink(missing_ok=True)
            raise
        return _public(account)


def authenticate(root: Path, username: str, password: str) -> dict | None:
    account = users(root).get(username.strip().lower())
    if not account or account.get("demo") or len(password) > 256:
        return None
    try:
        actual = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(account["salt"]),
                                     account["iterations"]).hex()
        if hmac.compare_digest(actual, account["password_hash"]):
            account_dir(root, account)
            return _public(account)
    except (KeyError, TypeError, ValueError) as exc:
        raise KesalahanData("Data kredensial akun tidak valid.") from exc
    return None


def demo_account(root: Path) -> dict:
    with _LOCK:
        records = users(root)
        if "demo_faris" not in records:
            # Username internal dipertahankan agar token dan direktori lama tetap berlaku.
            records["demo_faris"] = {"id": uuid4().hex, "name": "NUTLOR",
                                     "username": "demo_faris", "avatar": "", "demo": True}
            atomic_json(root / "users.json", records)
        return _public(records["demo_faris"])


def save_image(root: Path, account: dict, content: bytes, kind: str) -> str:
    if kind not in {"avatars", "meal_photos"}:
        raise ValueError("Jenis media tidak valid.")
    if not content or len(content) > 8 * 1024 * 1024:
        raise ValueError("Ukuran foto maksimal 8 MB.")
    account_dir(root, account)
    try:
        with Image.open(io.BytesIO(content)) as source:
            if source.format not in {"JPEG", "PNG", "WEBP"} or source.width * source.height > 20_000_000:
                raise ValueError("Gunakan JPG, PNG, atau WebP maksimal 20 megapiksel.")
            source.load()
            picture = ImageOps.exif_transpose(source).convert("RGB")
            picture.thumbnail((480, 480) if kind == "avatars" else (1600, 1600))
            # Encode ulang untuk menghapus metadata dan menolak file bukan gambar.
            output = io.BytesIO()
            picture.save(output, format="JPEG", quality=88)
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as exc:
        raise ValueError("Foto tidak dapat dibaca. Pilih berkas gambar yang valid.") from exc
    relative = Path(kind) / account["id"] / f"{uuid4().hex}.jpg"
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(output.getvalue())
    return relative.as_posix()


def media_path(root: Path, account: dict, relative: str, kind: str = "meal_photos") -> Path:
    account_dir(root, account)
    base = (root / kind / account["id"]).resolve()
    path = (root / relative).resolve()
    if not path.is_relative_to(base):
        raise KesalahanData("Media tidak dimiliki akun aktif.")
    return path


def journal(root: Path, account: dict) -> list:
    path = account_dir(root, account) / "journal.json"
    records = baca_json(path) if path.exists() else []
    if not isinstance(records, list) or any(not isinstance(item, dict) for item in records):
        raise KesalahanData("Format jurnal foto tidak valid.")
    return records


PROFILE_MEDIA_VERSION = 2


def update_avatar(root: Path, account: dict, content: bytes | None) -> dict:
    """Ganti/hapus avatar milik akun; pulihkan berkas jika penulisan JSON gagal."""
    with _LOCK:
        records = users(root)
        stored = records.get(account["username"])
        if not stored or stored.get("id") != account.get("id"):
            raise KesalahanData("Akun tidak ditemukan.")
        old_relative = stored.get("avatar_path", stored.get("avatar", ""))
        old = media_path(root, stored, old_relative, "avatars") if old_relative else None
        relative = save_image(root, stored, content, "avatars") if content is not None else ""
        backup = None
        try:
            if old and old.is_file():
                backup = old.with_suffix(f".{uuid4().hex}.tmp")
                old.replace(backup)
            stored["avatar"] = relative
            stored["avatar_path"] = relative
            atomic_json(root / "users.json", records)
        except OSError:
            if backup and backup.exists():
                backup.replace(old)
            if relative:
                media_path(root, stored, relative, "avatars").unlink(missing_ok=True)
            raise
        if backup:
            backup.unlink(missing_ok=True)
        return _public(stored)


def delete_avatar(root: Path, account: dict) -> dict:
    return update_avatar(root, account, None)


def save_profile_avatar(data_dir, username, image_bytes, filename):
    if Path(filename).suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp"}:
        raise ValueError("Gunakan PNG, JPG, JPEG, atau WebP.")
    with _LOCK:
        account = users(data_dir).get(username)
        if not account:
            raise KesalahanData("Akun tidak ditemukan.")
        return update_avatar(data_dir, account, image_bytes)


def remove_profile_avatar(data_dir, username):
    with _LOCK:
        account = users(data_dir).get(username)
        if not account:
            raise KesalahanData("Akun tidak ditemukan.")
        return delete_avatar(data_dir, account)


def update_photo_location(root, account, photo_id, location):
    if not isinstance(location, str) or len(location) > 300:
        raise ValueError("Lokasi maksimal 300 karakter.")
    with _LOCK:
        stored = users(root).get(account["username"])
        if not stored or stored.get("id") != account.get("id"):
            raise KesalahanData("Akun tidak ditemukan.")
        records = journal(root, stored)
        item = next((item for item in records if item.get("id") == photo_id), None)
        if item is None:
            raise ValueError("Foto tidak ditemukan pada akun ini.")
        item["location"] = location.strip()
        atomic_json(account_dir(root, stored) / "journal.json", records)


def add_photo(root: Path, account: dict, content: bytes, caption: str, food: str, day: str, location: str = "") -> None:
    date.fromisoformat(day)
    if not isinstance(location, str) or len(location) > 300:
        raise ValueError("Lokasi maksimal 300 karakter.")
    if not food.strip() or len(food) > 200 or len(caption) > 1000:
        raise ValueError("Isi nama makanan (maksimal 200 karakter) dan caption maksimal 1000 karakter.")
    with _LOCK:
        records = journal(root, account)
        relative = save_image(root, account, content, "meal_photos")
        records.append({"id": uuid4().hex, "path": relative, "caption": caption.strip(),
                        "nama_makanan": food.strip(), "tanggal": day, "location": location.strip()})
        try:
            atomic_json(account_dir(root, account) / "journal.json", records)
        except OSError:
            media_path(root, account, relative).unlink(missing_ok=True)
            raise
