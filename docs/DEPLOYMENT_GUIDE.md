# Installation and operations

[Offline setup](OFFLINE_INSTALLATION.md) · [Architecture](ARCHITECTURE.md) · [Verification scope](TEST_REPORT.md)

Use a clean writable location. A source installation keeps runtime folders under `source/`. A portable installation keeps them beside the launcher. Never replace an existing data directory with a fresh checkout. Keep credentials, images, generated files and backups out of Git.

## Linux development

From the repository root, use CPython 3.12 with venv support. Creating a new environment and fetching packages require a suitable Python distribution and package source. Review used an existing environment with the pinned dependencies.

```bash
cd source
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py check
python manage.py migrate --check
```

Choose one initialization path below. Start with `python serve.py`. Under default settings open `http://127.0.0.1:8080/`. Keep the process running. Use Ctrl+C to stop. The review ran this entry point on a separate loopback port to isolate test data.

## Windows source installation

Target Windows 10 or 11 x64 with the Python launcher and x64 CPython 3.12. Commands below are for Command Prompt. The BAT files were inspected, not executed on native Windows.

```bat
cd source
scripts\setup_online.bat
scripts\init_database.bat
.venv\Scripts\activate.bat
```

Stop on errors. The first script checks architecture, creates the environment and installs pins. The second migrates and collects static assets. For disconnected deployment substitute the [offline setup](OFFLINE_INSTALLATION.md). Choose one initialization path, then run `scripts\start_local.bat`. It checks Django and starts Waitress.

## Initialize accounts and templates

Run from `source/` with its environment activated. **Choose one path.**

| Goal | Command | Result |
|---|---|---|
| Empty operational workspace for evaluation | `python manage.py createsuperuser` | Enter a unique username as Employee ID, full name and strong password. Superusers have application Admin access. |
| Populated demonstration | `python manage.py demo` | On a database without users or requests, sets up DEMO-ADMIN and DEMO-USER, sample catalogs, requests and templates. Enter and confirm each password. |

For a clean workspace, register approved templates through [System Settings](EXCEL_TEMPLATE_MAPPING.md) before exporting. To test with blank demonstrations instead, run `python manage.py demo_templates` on the fresh workspace. Avoid reinitializing templates on a configured installation. Some seeded requests lack photos. Use newly entered lines for submission acceptance.

In local mode the sign-in page also permits enrollment from loopback with a local Host header. The first registered account becomes Admin. Protect the host during setup. Active registration on a shared local machine deserves explicit review.

## Portable Windows demonstration

Extract the full [ZIP](../downloads/SLA_RMS_Portable_x64.zip) into its own writable directory. Keep `_internal` intact. Run `SLA_RMS.exe`. Startup migrates and initializes templates when needed. Follow the browser or check `logs/launcher.log`. The usual address is `http://127.0.0.1:2707/`. A busy port can trigger a temporary local port. Closing the browser leaves the host running. Use `Stop_SLA_RMS.exe` to stop it for everyone. These steps await Windows verification.

## Internal LAN

Shared hosting is deferred. Localhost points to each visitor's own device. A working LAN link requires a running approved host, restricted network access and a reachable name. A shared folder cannot serve HTTP.

For an approved source deployment, configure the private `source/.env` using [the example](../source/.env.example) as a starting point. Keep actual addresses and secrets out of the repository.

| Variable | Meaning |
|---|---|
| `RMS_BIND` | Approved private RFC1918 IPv4 interface for LAN mode |
| `RMS_HOSTS` | Space-separated allowed hosts, including that address and any approved name. Wildcard is rejected. |
| `RMS_PORT` | Available approved TCP port, default 8080 for source |
| `RMS_TLS` | Value 1 sets secure cookies and HTTPS scheme. A separate TLS endpoint is required. |

Only after IT approval, use `python serve.py --lan` or `scripts\start_lan.bat` on Windows. LAN mode disables local enrollment. Arrange TLS termination, restrict direct backend access and validate sign-in, CSRF, uploads and download access from an authorized second machine. Check the real client address available to login throttling. The portable launcher can load a legacy network file even though the UI no longer manages it. Review old installations before startup.

## Backup and restore

1. Stop all writers. Ensure free space and authorized access. For source installations with the environment active, run `python scripts/storage.py backup` or `scripts\backup_data.bat` on Windows. Save the reported timestamped folder to protected separate storage.
2. Retain `manifest.json`, the main and both account databases, `data/secret`, media, templates, exports and any included `.env`. The backup excludes application binaries, logs and legacy `data/network.json`. Record approved deployment settings separately. Checksums detect corruption but do not authenticate an untrusted backup.
3. Prepare a clean, matching source copy with dependencies. **Restore before any Django command**, including check, which can initialize files. Run `python scripts/storage.py restore` or `scripts\restore_data.bat`. At the prompt supply the trusted backup directory containing the manifest. Existing nonempty targets are refused.
4. The script verifies the manifest, SQLite integrity and foreign keys, stages the files and checks again. After restore run `python manage.py migrate --check` and `python manage.py collectstatic --noinput`. If migrations are pending, verify the intended version before proceeding.
5. Start locally in isolation. Check both roles, a known request and its photo, the current template and an older download. Retain the original stopped installation until acceptance. If recovery fails, stop the replacement and return to the untouched copy.

The scripts resolve their own project root. Running the source command does not back up a separate portable installation. For portable evaluation, stop the launcher and retain a protected full directory copy. Test any portable recovery on a separate Windows machine before relying on it.
