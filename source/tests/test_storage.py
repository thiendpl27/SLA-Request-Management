import sqlite3
import tempfile
from contextlib import closing
from pathlib import Path
from unittest import TestCase

from scripts.storage import PARTS, backup, before_upgrade, manifest, restore, verify


class BackupTest(TestCase):
    def test_verified_pre_upgrade_backup(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertIsNone(before_upgrade(root, "first"))
            data = root / "data"
            data.mkdir()
            (data / "secret").write_text("testing")
            (data / "network.json").write_text("{}")
            with closing(sqlite3.connect(data / "rms.sqlite3")) as db:
                db.execute("CREATE TABLE django_migrations (app TEXT, name TEXT)")
                db.execute("INSERT INTO django_migrations VALUES ('rms','0002_local_credentials')")
                db.commit()
            with self.assertRaisesRegex(ValueError, "Missing account database"):
                before_upgrade(root, "second")
            for role in ("admin", "user"):
                with closing(sqlite3.connect(data / f"{role}_account.sqlite3")) as db:
                    db.execute("CREATE TABLE accounts (id INTEGER)")
            (data / "installed-build").write_text("first")
            self.assertIsNone(before_upgrade(root, "first"))
            saved = before_upgrade(root, "second")
            verify(saved)
            self.assertEqual((saved / "data/network.json").read_text(), "{}")
            self.assertEqual((data / "installed-build").read_text(), "first")

    def test_restore(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for part in PARTS[:-1]:
                (root / part).mkdir()
            for name in [
                "data/secret",
                "media/image",
                "excel_templates/demo.xlsx",
                "exported_files/test.xlsx",
                ".env",
            ]:
                (root / name).write_text("demo")
            for name in ("admin_account.sqlite3", "user_account.sqlite3"):
                with closing(sqlite3.connect(root / "data" / name)) as accounts:
                    accounts.execute("CREATE TABLE accounts (id INTEGER)")
            with closing(sqlite3.connect(root / "data/rms.sqlite3")) as db:
                db.execute("CREATE TABLE demo (id INTEGER)")
                db.execute("INSERT INTO demo VALUES (1)")
                db.commit()
                source = backup(root)
            dest = root / "fresh"
            dest.mkdir()
            restore(source, dest)
            self.assertEqual(manifest(source), manifest(dest))
            with closing(sqlite3.connect(dest / "data/rms.sqlite3")) as restored:
                self.assertEqual(
                    restored.execute("SELECT id FROM demo").fetchall(), [(1,)]
                )
            with self.assertRaises(ValueError):
                restore(source, dest)
            (source / "media/image").write_text("corrupt")
            with self.assertRaises(ValueError):
                verify(source)
