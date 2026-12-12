"""Separate local credential databases, attached to the same SQLite transaction."""

from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from django.db import connection
from django.db.backends.signals import connection_created
from django.dispatch import receiver

STORES = {"ADMIN": "admin_account", "USER": "user_account"}
MARK = "!local:"


def marker(encoded):
    # An unusable Django password that also rotates the session key on reset.
    return MARK + sha256(encoded.encode()).hexdigest()


@lru_cache(maxsize=1)
def test_folder():
    return TemporaryDirectory(prefix="rms-test-accounts-")


@receiver(connection_created, dispatch_uid="rms.attach_accounts")
def attach(sender, connection, **kwargs):
    if connection.vendor != "sqlite" or connection.alias != "default":
        return
    db = Path(connection.settings_dict["NAME"])
    if db == Path(connection.settings_dict["TEST"]["NAME"]):
        db = Path(test_folder().name) / db.name
    prefix = "" if db.name == "rms.sqlite3" else db.stem + "_"
    migrated = (
        connection.connection.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='django_migrations'"
        ).fetchone()
        and connection.connection.execute(
            "SELECT 1 FROM django_migrations WHERE app='rms' AND name='0002_local_credentials'"
        ).fetchone()
    )
    for store in STORES.values():
        path = db.with_name(prefix + store + ".sqlite3")
        if migrated and not path.is_file():
            raise RuntimeError(
                f"Missing {path.name}. Restore the complete data folder."
            )
        connection.connection.execute(f"ATTACH DATABASE ? AS {store}", (str(path),))


def install(apps, schema_editor):
    with schema_editor.connection.cursor() as cursor:
        for store in STORES.values():
            cursor.execute(f"""CREATE TABLE IF NOT EXISTS {store}.accounts (
                user_id INTEGER PRIMARY KEY, employee_id TEXT UNIQUE NOT NULL,
                full_name TEXT NOT NULL, password_hash TEXT NOT NULL, active INTEGER NOT NULL
            )""")
            cursor.execute(f"SELECT COUNT(*) FROM {store}.accounts")
            if cursor.fetchone()[0]:
                raise RuntimeError(
                    "Existing account files detected. Restore all three databases together."
                )
        cursor.execute(
            "SELECT id, username, full_name, password, is_active, role, is_superuser FROM rms_user"
        )
        for pk, username, name, encoded, active, role, superuser in cursor.fetchall():
            store = STORES["ADMIN" if superuser else role]
            cursor.execute(
                f"INSERT INTO {store}.accounts VALUES (%s,%s,%s,%s,%s)",
                [pk, username, name, encoded, active],
            )
            cursor.execute(
                "UPDATE rms_user SET password=%s WHERE id=%s", [marker(encoded), pk]
            )


def credential(user):
    store = STORES[user.role]
    with connection.cursor() as cursor:
        cursor.execute(
            f"""SELECT password_hash FROM {store}.accounts
            WHERE user_id=%s AND employee_id=%s AND active=1""",
            [user.pk, user.username],
        )
        row = cursor.fetchone()
    return row[0] if row and marker(row[0]) == user.password else None


def write(user, encoded):
    store = STORES[user.role]
    with connection.cursor() as cursor:
        for table in STORES.values():
            cursor.execute(f"DELETE FROM {table}.accounts WHERE user_id=%s", [user.pk])
        cursor.execute(
            f"INSERT INTO {store}.accounts VALUES (%s,%s,%s,%s,%s)",
            [user.pk, user.username, user.full_name, encoded, user.is_active],
        )


def previous(pk, token):
    with connection.cursor() as cursor:
        for store in STORES.values():
            cursor.execute(
                f"SELECT password_hash FROM {store}.accounts WHERE user_id=%s", [pk]
            )
            row = cursor.fetchone()
            if row and marker(row[0]) == token:
                return row[0]
    raise ValueError(
        "Account data changed or missing. Reload or restore the matching backup."
    )
