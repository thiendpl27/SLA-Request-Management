"""Host-only SQLite snapshot and non-overwriting recovery."""

import hashlib
import json
import shutil
import sqlite3
import sys
import tempfile
from contextlib import closing
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PARTS = ("data", "media", "excel_templates", "exported_files", ".env")


def manifest(root):
    result = {}
    for part in PARTS:
        path = root / part
        for file in [path, *path.rglob("*")]:
            if file.is_symlink() or file.is_junction():
                raise ValueError("Links not allowed")
            if file.is_file():
                with file.open("rb") as fp:
                    result[file.relative_to(root).as_posix()] = hashlib.file_digest(
                        fp, "sha256"
                    ).hexdigest()
    return result


def verify(root):
    if manifest(root) != json.loads((root / "manifest.json").read_text()):
        raise ValueError("Backup checksum mismatch")
    for name in ("rms.sqlite3", "admin_account.sqlite3", "user_account.sqlite3"):
        if name != "rms.sqlite3" and not (root / "data" / name).exists():
            # Legacy backups predate separate account files.
            with closing(
                sqlite3.connect(
                    (root / "data/rms.sqlite3").as_uri() + "?mode=ro", uri=True
                )
            ) as main:
                if main.execute(
                    "SELECT 1 FROM django_migrations WHERE app='rms' AND name='0002_local_credentials'"
                ).fetchone():
                    raise ValueError("Missing account database")
            continue
        with closing(
            sqlite3.connect((root / "data" / name).as_uri() + "?mode=ro", uri=True)
        ) as db:
            if (
                db.execute("PRAGMA integrity_check").fetchone() != ("ok",)
                or db.execute("PRAGMA foreign_key_check").fetchone()
            ):
                raise ValueError("Database integrity check failed")


def backup(root):
    output = root / "backups" / datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    (output / "data").mkdir(parents=True)
    for name in ("rms.sqlite3", "admin_account.sqlite3", "user_account.sqlite3"):
        source = root / "data" / name
        # Pre-0002 installations have no role databases. verify() checks
        # migration history and rejects incomplete modern snapshots.
        if name != "rms.sqlite3" and not source.exists():
            continue
        with (
            closing(sqlite3.connect(source.as_uri() + "?mode=ro", uri=True)) as src,
            closing(sqlite3.connect(output / "data" / name)) as dest,
        ):
            src.backup(dest)
    shutil.copy2(root / "data/secret", output / "data/secret")
    if (root / "data/network.json").is_file():
        shutil.copy2(root / "data/network.json", output / "data/network.json")
    for part in PARTS[1:]:
        path = root / part
        if path.is_dir():
            shutil.copytree(path, output / part, symlinks=True)
        elif path.exists():
            shutil.copy2(path, output / part)
    (output / "manifest.json").write_text(json.dumps(manifest(output), indent=2))
    verify(output)
    return output


def before_upgrade(root, build_id):
    """Run under the portable startup lock before Django opens any database."""
    data = root / "data"
    if not (data / "rms.sqlite3").exists():
        return None
    marker = data / "installed-build"
    if marker.exists() and marker.read_text(encoding="ascii").strip() == build_id:
        return None
    return backup(root)


def restore(source, root):
    verify(source)
    for part in PARTS:
        path = root / part
        if path.exists() and (not path.is_dir() or any(path.iterdir())):
            raise ValueError(
                "Restore requires a clean installation. Existing data: " + part
            )
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        stage = Path(tmp)
        for part in PARTS:
            path = source / part
            if path.is_dir():
                shutil.copytree(path, stage / part)
            elif path.exists():
                shutil.copy2(path, stage / part)
        shutil.copy2(source / "manifest.json", stage)
        verify(stage)
        for part in PARTS:
            path = stage / part
            if path.is_dir():
                (root / part).mkdir(exist_ok=True)
                for child in path.iterdir():
                    child.rename(root / part / child.name)
            elif path.exists():
                path.rename(root / part)
    return root


if __name__ == "__main__":
    if sys.argv[1] == "backup":
        print(backup(ROOT))
    elif sys.argv[1] == "restore":
        source = Path(input("Trusted backup folder: ").strip().strip('"')).resolve()
        print(restore(source, ROOT))
