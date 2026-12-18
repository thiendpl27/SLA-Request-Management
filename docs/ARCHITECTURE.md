# Developer setup and architecture

[Home](../README.md) · [Windows build](../source/packaging_windows/README.md) · [Portable installation](DEPLOYMENT_GUIDE.md)

## Run locally

Use a clean checkout and Python 3.12. Run from the repository root.

```bash
cd source
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py demo
python serve.py
```

The demo command prompts for passwords and requires an empty test database. For an empty workspace use `python manage.py createsuperuser` instead and register templates in System Settings. The default source URL is `http://127.0.0.1:8080/`.

On Windows, open Command Prompt in `source/`. Run `scripts\setup_online.bat` and `scripts\init_database.bat`, initialize the accounts using `.venv\Scripts\python.exe manage.py demo` on an empty test database, then run `scripts\start_local.bat`.

For offline source setup, run `scripts\prepare_offline.bat` on a connected preparation machine. Transfer the clean source and matching `wheelhouse/` to a Windows x64 target with Python 3.12. Substitute `scripts\setup_offline.bat` for online setup. The portable ZIP already contains the runtime.

## Code map

| Location | Purpose |
|---|---|
| [config](../source/config/) | Django settings, URL routing and WSGI entry point |
| [rms](../source/rms/) | Accounts, permissions, catalog, request lifecycle, migrations and Excel services |
| [templates](../source/templates/) and [static](../source/static/) | Server-rendered forms, local styles and browser interactions |
| [scripts](../source/scripts/) | Environment setup, launch, backup, restore and browser checks |
| [tests](../source/tests/) | Application and concurrency tests |
| [packaging_windows](../source/packaging_windows/) | Native launcher and portable builder |

Waitress runs Django. WhiteNoise serves local assets. Authentication and role checks protect requests and file downloads. The main SQLite database holds profiles, requests and export records. Attached Admin and User databases hold password hashes. Back up the full data directory with all application files using the [recovery procedure](DEPLOYMENT_GUIDE.md#manual-backup-and-restore).

Request items store copies of catalog values and image references. An export batch owns output rows. Each source record links one original item to its row. Source links prevent repeated export. SQLite serializes writes. Filesystem changes do not roll back with database transactions.

## Checks

Run from `source/` with the virtual environment active.

```bash
python manage.py check
python manage.py migrate --check
python manage.py makemigrations --check --dry-run
python manage.py test --noinput
```

For the optional browser test, run `scripts/browser_smoke.py` with a Python interpreter that has Playwright installed. Keep the application environment at `source/.venv` and set `CHROMIUM_BIN` to the Chromium executable if needed.

## Shared hosting

The portable Windows build serves localhost and automatically selects one private LAN address after Admin setup. Source LAN operation requires IT-approved HTTPS termination, an approved private interface, explicit allowed hosts and restricted backend access. See [environment options](../source/.env.example). Setting `RMS_TLS=1` enables secure cookies and an HTTPS URL scheme. It does not provide encryption by itself.
