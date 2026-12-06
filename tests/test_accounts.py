"""Keamanan dasar akun lokal, isolasi, dan integritas jurnal foto."""
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

from nutrikos import accounts
from nutrikos.storage import KesalahanData


class TestAccounts(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.a = accounts.register(self.root, "Alya", "alya", "secret123")
        self.b = accounts.register(self.root, "Bima", "bima", "secret123")

    def picture(self):
        result = io.BytesIO()
        Image.new("RGB", (16, 16), "orange").save(result, "PNG")
        return result.getvalue()

    def test_login_salt_and_duplicate(self):
        self.assertEqual(accounts.authenticate(self.root, " ALYA ", "secret123"), self.a)
        self.assertIsNone(accounts.authenticate(self.root, "alya", "wrong"))
        records = accounts.users(self.root)
        self.assertNotEqual(records["alya"]["password_hash"], records["bima"]["password_hash"])
        self.assertNotIn("secret123", (self.root / "users.json").read_text())
        with self.assertRaises(ValueError):
            accounts.register(self.root, "Duplicate", "Alya", "secret123")
        with self.assertRaises(ValueError):
            accounts.register(self.root, "Demo", "demo_faris", "secret123")

    def test_avatar_replace_delete_and_session_survives(self):
        token = accounts.create_session_token(self.root, self.a)
        first = accounts.update_avatar(self.root, self.a, self.picture())
        old_path = accounts.media_path(self.root, first, first["avatar"], "avatars")
        second = accounts.update_avatar(self.root, first, self.picture())
        self.assertFalse(old_path.exists())
        self.assertEqual(accounts.resolve_session_token(self.root, token), second)
        path = accounts.media_path(self.root, second, second["avatar"], "avatars")
        with patch.object(accounts, "atomic_json", side_effect=OSError("disk penuh")):
            for content in (self.picture(), None):
                with self.assertRaises(OSError):
                    accounts.update_avatar(self.root, second, content)
                self.assertTrue(path.exists())
                self.assertEqual(accounts.users(self.root)["alya"]["avatar"], second["avatar"])
        self.assertEqual(len(list(path.parent.iterdir())), 1)
        with self.assertRaises(KesalahanData):
            accounts.delete_avatar(self.root, dict(self.b, id=self.a["id"]))
        cleared = accounts.delete_avatar(self.root, second)
        self.assertFalse(path.exists())
        self.assertEqual(cleared["avatar"], "")
        self.assertEqual(accounts.resolve_session_token(self.root, token), cleared)

    def test_journal_location_optional(self):
        accounts.add_photo(self.root, self.a, self.picture(), "", "Nasi", "2026-12-06", " Kantin UI & Kopi ")
        accounts.add_photo(self.root, self.a, self.picture(), "", "Buah", "2026-12-06")
        items = accounts.journal(self.root, self.a)
        self.assertEqual(items[0]["location"], "Kantin UI & Kopi")
        self.assertEqual(items[1]["location"], "")
        accounts.update_photo_location(self.root, self.a, items[0]["id"], "Depok")
        self.assertEqual(accounts.journal(self.root, self.a)[0]["location"], "Depok")
        with self.assertRaises(ValueError):
            accounts.update_photo_location(self.root, self.b, items[0]["id"], "Wrong account")
        with patch.object(accounts, "atomic_json", side_effect=OSError("disk penuh")):
            with self.assertRaises(OSError):
                accounts.update_photo_location(self.root, self.a, items[0]["id"], "Changed")
        self.assertEqual(accounts.journal(self.root, self.a)[0]["location"], "Depok")

    def test_named_avatar_helpers_and_legacy_avatar(self):
        account = accounts.save_profile_avatar(self.root, self.a["username"], self.picture(), "photo.png")
        self.assertEqual(account["avatar_path"], account["avatar"])
        self.assertEqual(accounts.users(self.root)["alya"]["avatar_path"], account["avatar_path"])
        self.assertTrue(accounts.media_path(self.root, account, account["avatar_path"], "avatars").exists())
        cleared = accounts.remove_profile_avatar(self.root, "alya")
        self.assertEqual(cleared["avatar_path"], "")

    def test_private_photos_and_invalid_images(self):
        accounts.add_photo(self.root, self.a, self.picture(), "Cerita", "Nasi", "2026-12-06")
        record = accounts.journal(self.root, self.a)[0]
        self.assertEqual(record["caption"], "Cerita")
        self.assertTrue(accounts.media_path(self.root, self.a, record["path"]).exists())
        self.assertEqual(accounts.journal(self.root, self.b), [])
        with self.assertRaises(KesalahanData):
            accounts.media_path(self.root, self.b, record["path"])
        with self.assertRaises(KesalahanData):
            accounts.media_path(self.root, self.a, "../../users.json")
        for content in (b"not a photo", b"a" * (8 * 1024 * 1024 + 1)):
            with self.assertRaises(ValueError):
                accounts.add_photo(self.root, self.a, content, "", "Nasi", "2026-12-06")
        self.assertEqual(len(accounts.journal(self.root, self.a)), 1)

    def test_failed_write_removes_orphan_photo(self):
        with patch.object(accounts, "atomic_json", side_effect=OSError("disk penuh")):
            with self.assertRaises(OSError):
                accounts.add_photo(self.root, self.a, self.picture(), "", "Nasi", "2026-12-06")
        self.assertEqual(list((self.root / "meal_photos").rglob("*.jpg")), [])

    def test_corrupt_registry_is_not_overwritten(self):
        path = self.root / "users.json"
        path.write_text("invalid json")
        with self.assertRaises(KesalahanData):
            accounts.demo_account(self.root)
        self.assertEqual(path.read_text(), "invalid json")

    def test_session_token_restore_and_revoke(self):
        token_a = accounts.create_session_token(self.root, self.a)
        token_b = accounts.create_session_token(self.root, self.b)
        self.assertNotEqual(token_a, token_b)
        self.assertEqual(len(token_a), 32)
        self.assertEqual(accounts.resolve_session_token(self.root, token_a), self.a)
        self.assertNotIn("password_hash", accounts.resolve_session_token(self.root, token_a))
        import json
        records = json.loads((self.root / "active_sessions.json").read_text())
        self.assertEqual(records, {token_a: "alya", token_b: "bima"})
        accounts.revoke_session_token(self.root, token_a)
        accounts.revoke_session_token(self.root, token_a)
        self.assertIsNone(accounts.resolve_session_token(self.root, token_a))
        self.assertEqual(accounts.resolve_session_token(self.root, token_b), self.b)
        self.assertIsNone(accounts.resolve_session_token(self.root, "invalid"))
        self.assertIsNone(accounts.resolve_session_token(self.root, "x" * 32))

    def test_session_file_corrupt_and_deleted_account(self):
        token = accounts.create_session_token(self.root, self.a)
        records = accounts.users(self.root)
        del records["alya"]
        accounts.atomic_json(self.root / "users.json", records)
        self.assertIsNone(accounts.resolve_session_token(self.root, token))
        path = self.root / "active_sessions.json"
        path.write_text("[]")
        with self.assertRaises(KesalahanData):
            accounts.create_session_token(self.root, self.b)
        self.assertEqual(path.read_text(), "[]")

    def test_demo_name_migration_preserves_identity_and_sessions(self):
        import json
        demo = accounts.demo_account(self.root)
        self.assertEqual(demo["name"], "NUTLOR")
        token = accounts.create_session_token(self.root, demo)
        records = accounts.users(self.root)
        records[demo["username"]]["name"] = "fArIs Muhammad"
        records["alya"]["name"] = "Faris Pribadi"
        accounts.atomic_json(self.root / "users.json", records)
        sessions_before = (self.root / "active_sessions.json").read_bytes()
        restored = accounts.resolve_session_token(self.root, token)
        self.assertEqual(restored, demo)
        saved = json.loads((self.root / "users.json").read_text())
        self.assertEqual(saved[demo["username"]]["name"], "NUTLOR")
        self.assertEqual(saved["alya"]["name"], "Faris Pribadi")
        self.assertEqual((self.root / "active_sessions.json").read_bytes(), sessions_before)
        self.assertEqual(accounts.demo_account(self.root), demo)


if __name__ == "__main__":
    unittest.main()
