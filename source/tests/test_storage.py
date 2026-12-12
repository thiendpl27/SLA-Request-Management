import sqlite3
import tempfile
from contextlib import closing
from pathlib import Path
from unittest import TestCase

from scripts.storage import PARTS, backup, manifest, restore, verify


class BackupTest(TestCase):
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
