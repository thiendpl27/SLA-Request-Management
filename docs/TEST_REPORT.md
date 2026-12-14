# Test report · V1.0

[Review](VERSION_REVIEW.md) · [Feature classifications](FEATURE_STATUS.md) · [Limitations](KNOWN_ISSUES.md)

**Baseline** — `60917ed53c70cdbf9b4efdd62e9f7cc5eec55a8f` on 14 December 2026. Linux x86-64, CPython 3.12.14, Django 5.2.20, SQLite and Chromium 156.0.8078.79. Test databases and browser fixtures were isolated from operational data. Only fictional records appear in evidence.

## Executed checks

| Command or procedure | Observed result |
|---|---|
| `python -m pip check` | No broken requirements in the existing environment |
| `python manage.py check` | No issues |
| `python manage.py check --deploy` | Four warnings under local defaults, detailed [here](KNOWN_ISSUES.md) |
| `python manage.py makemigrations --check --dry-run` | No changes detected |
| `python manage.py migrate --noinput` and `python manage.py migrate --check` | Empty database initialized through RMS migration 0005. No unapplied migrations |
| `python manage.py collectstatic --noinput` | 17 static files copied on a clean run |
| `createsuperuser` with temporary test input | Verified the resulting account has application Admin privileges |
| `demo` and `demo_templates` | Populated isolated fixtures and generated both demonstration workbooks |
| `python manage.py test --noinput -v 2` | Baseline 62 passed in 15.473 seconds |
| `python manage.py test --noinput` | Repeat after tooling edits, 62 passed in 13.985 seconds |
| `python3 scripts/browser_smoke.py` | Browser OK before and after the readiness change |
| Independent Playwright run against `serve.py` | Submitted a two-line PR, resolved MR code, generated and downloaded PR and MR files, completed exported work. No captured page exceptions or HTTP responses at 400 or higher |
| `scripts/storage.py` via Python | Created a backup, verified clean-target restore and observed refusal on a second restore to populated data |
| Local wheel resolution | Isolated pip dry run with no index, win_amd64, CPython 3.12 and cp312 resolved all 11 pins from an existing wheel cache |
| [Cross-build](../source/packaging_windows/README.md) | Zig 0.13.0 compiled the GUI launcher. Builder accepted the cached runtime checksum and assembled the portable ZIP. Both archives passed ZIP CRC checks. |

## What the tests cover

| Evidence | Checks |
|---|---|
| [Account tests](../source/tests/test_local_accounts.py) and [core suite](../source/tests/test_rms.py) | First and later enrollment, remote denial, invalid passwords, authentication, throttle, CSRF, forced change, role checks, last Admin and access to private images |
| [Dashboard](../source/tests/test_dashboard.py), [language](../source/tests/test_languages.py) and [search](../source/tests/test_equipment_search.py) | Counts, routes, date defaults, older work, separate fields and language switching |
| [Core suite](../source/tests/test_rms.py) | Multiple lines, draft deletion, pending edits, image validation, optional MR photo, master reuse, historical specification and image references, active switch, new material defaults |
| [Rejection](../source/tests/test_rejection.py) | Unauthorized action denial, pending actions, rejection and preserving prior export |
| Core workbook and concurrency tests | Mapping, failed replacement, private downloads, unchanged pending selection, whole-request enforcement, double submit, edit and export races, simultaneous master creation |
| [Storage](../source/tests/test_storage.py) and [network](../source/tests/test_network.py) | Recovery, legacy configuration, removed network UI, invalid settings and listener fallback |

These are functional and regression results. No coverage percentage, stress-test capacity or security certification was measured.

## Browser procedure and evidence

From `source/` create the pinned `.venv`, then use a separate QA interpreter with Playwright and a compatible Chromium installation. The [smoke script](../source/scripts/browser_smoke.py) defaults to `/usr/bin/chromium` and supports `CHROMIUM_BIN`. Leave loopback port 8975 free. The script copies code into temporary storage, initializes a disposable database, runs Waitress and blocks non-local browser requests. Playwright is a QA tool only.

- The smoke run checked both themes, authentication, navigation, form interactions, role-specific controls, review, status changes, template activation and history download. Width checks covered 1440, 1150, 740 and 390 CSS pixels, with four, three, two and one form columns respectively.
- The separate evidence run used a temporary local installation on loopback. Desktop viewport was 1600 × 1000 and mobile was 390 × 844. Full-page captures may be taller. The run customized the demonstration data with fictional identities, component illustrations and three cable requests. Running the unmodified demo command creates different example records.
- [Evidence directory](assets/screenshots/) contains 35 original application captures, three numbered copies and two worksheet readbacks. Numbered overlays were added only for the copies. No duplicate-detection or consolidation screen exists, so numbers 21 and 22 are intentionally absent.
- openpyxl reopened the actual downloaded files. MR B3 was the text `0003` and the three quantities were 20, 30 and 50. PR had three embedded images. The worksheet pictures show browser-rendered cell contents and anchor positions. Native Excel rendering, printing and company template fidelity remain untested.

## Build comparison

The checked-in ZIP and local rebuild each had 4,839 members with identical path sets. Comparing member bytes after skipping the 16-byte header for Python bytecode left two differences, `SLA_RMS.exe` and `Stop_SLA_RMS.exe`. The differing bytes were confined to the PE COFF timestamp field. This comparison does not authenticate the binaries. Neither ZIP contained a .sqlite3 or .env entry. The repository download remains unchanged.

**External acceptance required** — Windows BAT and executable startup, fresh online and air-gapped Windows setup, managed browsers, isolated restore on Windows, approved workbooks, LAN access and HTTPS. Linux browser checks do not establish physical mobile or Windows compatibility.

## Documentation checks

A local path and heading check resolved 242 Markdown and HTML references across 29 tracked Markdown files. All 40 PNGs decoded successfully, both SVGs parsed and rendered locally and every documentation image has a reference. Eight Mermaid blocks are included. GitHub rendering of Mermaid remains a visual review step.
