![SLA RMS — Industrial request management from equipment selection to Excel delivery](docs/assets/banner.svg)

<h1 align="center">SLA Request Management System</h1>
<p align="center">Create a request, reuse verified item descriptions and trace every exported row to its source.</p>

![V1.0 demo, Django 5.2.20, Python 3.12, SQLite, Windows x64 target, Linux packaging build and 62 tests passed](docs/assets/status.svg)

<p align="center"><a href="https://github.com/thiendpl27/SLA-Request-Management/blob/caa9d2103dec98e1e014a297053c9cd2870fe841/docs/USER_GUIDE.md">User guide</a> · <a href="https://github.com/thiendpl27/SLA-Request-Management/blob/caa9d2103dec98e1e014a297053c9cd2870fe841/docs/ADMIN_GUIDE.md">Administrator guide</a> · <a href="https://github.com/thiendpl27/SLA-Request-Management/blob/caa9d2103dec98e1e014a297053c9cd2870fe841/docs/DEPLOYMENT_GUIDE.md">Installation</a> · <a href="https://github.com/thiendpl27/SLA-Request-Management/blob/caa9d2103dec98e1e014a297053c9cd2870fe841/docs/VERSION_REVIEW.md">Version review</a></p>

> **Internal evaluation build.** The linked evaluation documents and screenshots describe the earlier baseline. This branch adds draft protection, identity checks, optional Excel grouping and pre-update backups. The badges record the [review run](https://github.com/thiendpl27/SLA-Request-Management/blob/caa9d2103dec98e1e014a297053c9cd2870fe841/docs/TEST_REPORT.md) against `60917ed`. The Windows ZIP was built and inspected on Linux. Native Windows operation and company templates still need acceptance testing. Use fictional data over HTTP.

## Contents

| For requesters | For administrators | For engineering and IT |
|---|---|---|
| [Overview](#project-overview) · [Highlights](#key-highlights) | [Admin workspace](#administrator-workspace) | [Architecture](#system-architecture) · [Database](#database-architecture) |
| [Business challenges](#business-challenges) · [Solution](#system-solution) | [Lifecycle](#request-lifecycle) · [Permissions](#role-based-access-control) | [Stack](#technology-stack) · [Security](#security) |
| [Preview](#application-preview) · [User workspace](#user-workspace) | [Daily export](#daily-excel-export) · [Consolidation](#manual-request-consolidation) | [Installation](#installation-guide) · [Offline](#offline-installation) · [LAN](#internal-lan-deployment) |
| [Purchases](#purchase-request-management) · [Materials](#material-requisition-management) | [History](#export-history) · [Traceability](#data-integrity-and-traceability) | [Recovery](#backup-and-restore) · [Testing](#testing-and-quality-assurance) · [Structure](#project-structure) |
| [Equipment](#equipment-database) · [Material catalog](#material-database) | [Version status](#current-version-status) · [Limitations](#known-limitations) | [Roadmap](#development-roadmap) · [Usage](#license-and-usage) |

## Project overview

SLA RMS gives engineering teams a shared record of what someone requested, why they need it and which spreadsheet carried the order. A **Purchase Request (PR)** describes equipment to buy. A **Material Request (MR)** requisitions identified material for a product. The application manages requests through completion. Purchasing, inventory movements and supplier fulfillment remain external.

## Key highlights

- Search by equipment name or enter an exact material number. Reuse a specification without rewriting a previous order.
- Save incomplete drafts, review multiple lines and correct a pending request until processing or export begins.
- Select several pending requests of one type and generate a single workbook with individually traceable lines.
- Work with local assets, three interface languages and light or dark themes. This guide uses English and light mode.

## Business challenges

Two technicians can request the same cable for different builds. A single total loses their individual requirements. Copying a previous workbook can also drop leading zeros or duplicate an order. A revised equipment description should never silently change the record of a past purchase.

## System solution

| Decision | What the system does | What the operator checks |
|---|---|---|
| Reuse a part | Links a catalog entry and saves line values separately | Confirm the model and technical description |
| Revise a request | Checks the owner, state, version and export links | Refresh after a concurrent edit |
| Prepare a batch | Rechecks a signed preview and records one source per item | Check scope, quantities and the active template |
| Replace a lost download | Offers the stored workbook in history | Retrieve the existing batch |

## Application preview

![Personal dashboard with numbered controls](docs/assets/screenshots/02-user-dashboard-guide.png)

**1** Start a PR or MR. **2** Open a count to inspect matching requests. **3** Review recent changes. **4** Open the complete list. [Original dashboard](docs/assets/screenshots/02-user-dashboard.png)

<details><summary>Phone layouts and capture method</summary>

<img src="docs/assets/screenshots/27-mobile-interface.png" alt="Personal dashboard in a narrow Chromium viewport" width="310"> <img src="docs/assets/screenshots/32-mobile-material.png" alt="Material request with populated fields on a phone-sized screen" width="310">

[Capture notes](https://github.com/thiendpl27/SLA-Request-Management/blob/caa9d2103dec98e1e014a297053c9cd2870fe841/docs/TEST_REPORT.md) explain the fictional fixtures, annotation copies and workbook readbacks.

</details>

## User workspace

<details><summary>Sign-in and personal request list</summary>

![Employee ID sign-in and local enrollment](docs/assets/screenshots/01-login.png)
![Personal request history across dates](docs/assets/screenshots/11-my-requests.png)

</details>

Sign in with an Employee ID and password. Replace any temporary password in **My Profile** before continuing. The User dashboard counts personal requests, including drafts. Pending, In Progress and Completed cards link to matching lists. Rejected requests remain in history. The recent table shows up to eight records by update time.

Open **My Requests**, choose a date range or **All time**, search by code or item and open a row. Edit a draft, delete it after confirmation or submit it. Only its owner can delete a draft. A stale tab must reload the latest draft before deletion. Use the full request code to distinguish PR and MR results. Request and catalog lists show up to 50 results per page. Submission permanently removes user deletion and cancellation. See the [illustrated login and state guide](https://github.com/thiendpl27/SLA-Request-Management/blob/caa9d2103dec98e1e014a297053c9cd2870fe841/docs/USER_GUIDE.md).

## Administrator workspace

![Administrator dashboard with organization-wide queues and catalog counts](docs/assets/screenshots/17-admin-dashboard-guide.png)

**1** Open review or export. **2** Check pending work, processing, completions and catalog totals. **3** Inspect recent rows and export flags. **4** Open All Requests. [Original dashboard](docs/assets/screenshots/17-admin-dashboard.png)

**New Request** counts all pending requests. It is not a daily arrival count. Open **All Requests** to inspect each line. Viewing leaves the state unchanged. Use **Daily Export** for spreadsheet processing before marking work complete. Completing a request without a workbook requires confirmation and removes it from the export queue. Admins can also reject a pending or in-progress PR, even after export. The user sees Rejected without a reason. The [administrator walkthrough](https://github.com/thiendpl27/SLA-Request-Management/blob/caa9d2103dec98e1e014a297053c9cd2870fe841/docs/ADMIN_GUIDE.md) covers accounts, roles, catalog controls and settings.

## Purchase request management

![Purchase form showing a cooling fan selected from the Equipment Database](docs/assets/screenshots/05-equipment-autofill-guide.png)

**1** Search Item Name. **2** Check the copied specification and image. **3** Enter quantity. **4** Explain the purpose. **5** Add another item. **6** Save a draft. **7** Review, then submit on the confirmation screen. [Original form](docs/assets/screenshots/05-equipment-autofill.png)

For example, request four cooling fans and two limit sensors for a fixture. Every submitted purchase line needs an available image. A catalog photo can satisfy this rule. After changing the model or brand, select the equipment again or upload its correct photo. [See all fields and the two-line review](https://github.com/thiendpl27/SLA-Request-Management/blob/caa9d2103dec98e1e014a297053c9cd2870fe841/docs/USER_GUIDE.md#purchase-request).

```mermaid
flowchart LR
  A[Search equipment] --> B{Found?}
  B -->|Yes| C[Copy details]
  B -->|No| D[Enter new item]
  C --> E[Set quantity and purpose]
  D --> E
  E --> F[Save draft]
  F --> E
  E --> G[Review] --> H[Submit] --> I[Admin review] --> J[Excel export if needed]
```

## Material requisition management

Enter the complete Material Number as text. For `0003` the example form retrieves FPC Cable. Enter 12 for an assembly trial and review the product model. Changing the number clears the previous photo. Inactive numbers display a warning. A new number requires manual details on first use. Successful submission creates a reusable record. [Compare before and after](https://github.com/thiendpl27/SLA-Request-Management/blob/caa9d2103dec98e1e014a297053c9cd2870fe841/docs/USER_GUIDE.md#material-request).

```mermaid
flowchart LR
  A[Enter number] --> B{Exact lookup}
  B -->|Active| C[Populate material]
  B -->|Unknown| D[Enter new material]
  B -->|Inactive| E[Ask Admin]
  C --> F[Quantity and purpose]
  D --> F
  F --> G[Review and submit] --> H[Admin processing]
```

| Partial number | Exact match |
|---|---|
| ![Lookup pending with incomplete code](docs/assets/screenshots/09-material-search.png) | ![Material fields populated for the exact number](docs/assets/screenshots/10-material-autofill.png) |

## Equipment database

Both roles can search and reuse equipment. The PR suggestion box matches **Item Name** only. The separate [catalog](docs/assets/screenshots/15-equipment-database.png) offers broader filters. A known model and brand identify an existing entry even if a request has a different specification. Missing identifiers add a name check. Admins maintain shared values. The request retains its own description.

## Material database

[Product Model, Material Number and Item Name](docs/assets/screenshots/16-material-database.png) identify the product context, the unique text key and the material description. A Product Model describes where the material is used. It differs from a purchased device model. New materials start active. Admins can change availability and add optional photos. See [master data rules](https://github.com/thiendpl27/SLA-Request-Management/blob/caa9d2103dec98e1e014a297053c9cd2870fe841/docs/ADMIN_GUIDE.md#catalog-maintenance).

## Request lifecycle

<details><summary>Compare the user and administrator views of pending work</summary>

| Owner | Administrator |
|---|---|
| ![Pending purchase available for editing](docs/assets/screenshots/13-pending-request.png) | ![Pending purchase available for completion or rejection](docs/assets/screenshots/19-request-processing.png) |

</details>

```mermaid
stateDiagram-v2
  [*] --> Draft : Save
  [*] --> Pending : Submit
  Draft --> [*] : Owner deletes draft
  Draft --> Pending : Submit
  Pending --> Pending : Owner edit before lock
  Pending --> InProgress : Export or backend start
  Pending --> Completed : Admin completes
  InProgress --> Completed : Admin completes
  Pending --> Rejected : PR only
  InProgress --> Rejected : PR only
```

Processing or **any** export link locks user editing. Completion and rejection are final in the interface. A completed request cannot enter Daily Export. The separate start action exists in the backend only.

## Role-based access control

| Action | User | Admin |
|---|---|---|
| Create PR or MR, save and submit | Yes | Yes |
| Edit or delete a draft | Own only | Own only |
| Edit pending before processing and export | Own only | Own via endpoint, control hidden |
| Delete or cancel submitted work | No | No |
| Read own requests | Yes | Yes |
| Read other people's requests | No | Submitted requests only. Admins can reach their own drafts through **My drafts**. |
| Search equipment and materials | Yes | Yes |
| Directly modify catalog entries | No | Yes |
| Complete a PR or MR, reject a PR | No | Pending or In Progress |
| Select whole requests for one file | No | Yes |
| Combine compatible rows in Excel Preview | No | Yes |
| Export only part of a request | No | No |
| Export Excel, retrieve history or change templates | No | Yes |
| Manage employee accounts | No | Yes |

Submission by either role can register a previously unknown product. This grants no permission to overwrite an existing master.

## Daily Excel export

1. Open **Daily Export** and choose PR or MR. Select submission dates or **All pending requests** for carryover work.
2. Select whole requests. Inspect repeated names and quantities yourself. Only pending, unexported work qualifies.
3. Choose **Excel Preview**, compare rows with source requests and verify the template configured in **System Settings**.
4. Generate the file once. Check **Export History** and confirm the requests moved to In Progress.

![Selection of three pending material requests for one workbook](docs/assets/screenshots/20-daily-export.png)

```mermaid
flowchart LR
  A[Select pending requests] --> B[Inspect each line] --> C[Preview]
  C -->|Optional| M[Merge matching rows or undo] --> C
  C --> D{Still eligible?}
  D -->|No| A
  D -->|Yes| E[Write workbook] --> F[Record rows and sources] --> G[History and processing lock]
```

PR output includes image anchors, units and RFQ dates. MR output carries text identifiers and product models. [Compare previews and generated worksheets](https://github.com/thiendpl27/SLA-Request-Management/blob/caa9d2103dec98e1e014a297053c9cd2870fe841/docs/EXCEL_TEMPLATE_MAPPING.md).

## Manual request consolidation

**Rows stay separate by default.** In Excel Preview, check at least two matching rows and choose **Merge Selected**. Review the total and source lines. Use **Undo last merge** to reverse the most recent group. Verify the result before choosing **Export Excel**.

| Employee | Material | Quantity |
|---|---|---:|
| User A | FPC Cable | 20 |
| User B | FPC Cable | 30 |
| User C | FPC Cable | 50 |

Leave all three lines separate for 20, 30 and 50. Select A and B for two rows of 50 each. Select all three for one row of 100. Every mapped value except sequence and quantity must match, including any PR unit, image reference, remarks and RFQ date. The workbook links each output row through the database to all original items. Original quantities and purposes remain on the requests.

## Export history

Search by filename or time window, then click the [stored filename](docs/assets/screenshots/24-export-history.png) to download again. The displayed sequence is a list position. Batch ID, administrator, template and source links live in the database. A re-download creates no new batch.

## Data integrity and traceability

Unique submission tokens prevent repeated creation. Version checks protect edits. Line snapshots preserve requested text and image references across catalog changes. A unique source link blocks duplicate export. Audit entries capture changes. Keep media and Excel files with the database when backing up.

## System architecture

```mermaid
flowchart TD
  U[User browser] --> H[Localhost or approved LAN]
  A[Admin browser] --> H
  H --> W[Waitress web server] --> D[Django application]
  D --> S[Session and role checks] --> R[Request management]
  R --> M[Master data]
  R --> X[Excel services]
  M --> DB[(SQLite)]
  S --> DB
  X --> DB
  X --> F[Local workbooks and media]
  M --> F
  DB --> B[Stopped-host backup]
  F --> B
```

[Deployment boundaries and transaction flow](https://github.com/thiendpl27/SLA-Request-Management/blob/caa9d2103dec98e1e014a297053c9cd2870fe841/docs/ARCHITECTURE.md)

## Database architecture

A request owns many item snapshots. Each exported item points through a unique source record to a row, batch and versioned template. Separate role-specific SQLite files hold password hashes. [Entity relationship diagram and restore invariants](https://github.com/thiendpl27/SLA-Request-Management/blob/caa9d2103dec98e1e014a297053c9cd2870fe841/docs/DATABASE_DESIGN.md)

## Technology stack

| Layer | Components |
|---|---|
| Application | Python 3.12, Django 5.2.20, Waitress 3.0.2 |
| Interface | Django templates, JavaScript, local CSS, icons and WhiteNoise |
| Storage | SQLite and local files |
| Workbook and image processing | openpyxl, defusedxml and Pillow |
| Portable target | Windows x64, embedded CPython, native launcher |

[Exact dependency pins](source/requirements.txt)

## Security

Authentication, role checks, CSRF validation and restricted file access protect application routes. HTTP is unencrypted. Four Django deployment warnings remain under local defaults. Restrict filesystem access and use fictional data until IT approves transport, enrollment and backup controls. [Security findings](https://github.com/thiendpl27/SLA-Request-Management/blob/caa9d2103dec98e1e014a297053c9cd2870fe841/docs/KNOWN_ISSUES.md)

## Installation guide

**Linux development** from the repository root with Python 3.12 and an empty test database.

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

Open `http://127.0.0.1:8080/` under default source settings. The demo command prompts for passwords. For an empty workspace use `python manage.py createsuperuser` instead of demo. [Windows, environment and template instructions](https://github.com/thiendpl27/SLA-Request-Management/blob/caa9d2103dec98e1e014a297053c9cd2870fe841/docs/DEPLOYMENT_GUIDE.md)

## Offline installation

The [portable demo ZIP](downloads/SLA_RMS_Portable_x64.zip) includes its runtime. Extract before starting `SLA_RMS.exe`. Use `Stop_SLA_RMS.exe` to stop it. Windows source installation requires a prepared wheelhouse. [Offline checklist](https://github.com/thiendpl27/SLA-Request-Management/blob/caa9d2103dec98e1e014a297053c9cd2870fe841/docs/OFFLINE_INSTALLATION.md)

## Internal LAN deployment

The portable build binds only to loopback and ignores legacy LAN addresses. After creating the first administrator, set `RMS_DISABLE_SIGNUP=1` in the private `.env` and restart to disable local self-registration. LAN mode in the source launcher requires an approved HTTPS proxy and `RMS_TLS=1`. This setting alone does not provide encryption. A future shared host must stay online. GitHub stores the private project and has no role in serving requests. Normal use requires neither Codex nor an external database. [LAN prerequisites](https://github.com/thiendpl27/SLA-Request-Management/blob/caa9d2103dec98e1e014a297053c9cd2870fe841/docs/DEPLOYMENT_GUIDE.md#internal-lan)

## Backup and restore

The portable launcher verifies a backup before migrating an existing installation from another build. Keep a separate copy of the stopped installation before upgrading. Extract the new ZIP into a clean folder and follow the included upgrade instructions. For manual source backups, stop the application. From `source/` run `python scripts/storage.py backup`. Secure the complete resulting directory. Restore into a clean copy before starting Django. [Recovery procedure](https://github.com/thiendpl27/SLA-Request-Management/blob/caa9d2103dec98e1e014a297053c9cd2870fe841/docs/DEPLOYMENT_GUIDE.md#backup-and-restore)

## Testing and quality assurance

Run `python manage.py check`, `python manage.py migrate --check` and `python manage.py test --noinput` from initialized source. The [test report](https://github.com/thiendpl27/SLA-Request-Management/blob/caa9d2103dec98e1e014a297053c9cd2870fe841/docs/TEST_REPORT.md) separates automated assertions, browser evidence and external acceptance.

## Project structure

| Location | Responsibility |
|---|---|
| [source](source/) | Django application, settings, templates and local assets |
| [source/rms](source/rms/) | Domain models, workflows, migrations and tests |
| [source/scripts](source/scripts/) | Setup, startup, storage and browser checks |
| [source/packaging_windows](source/packaging_windows/) | Portable build inputs |
| [downloads](downloads/) | Existing Windows package |
| [docs/assets](docs/assets/) | README banner, badges and application screenshots |

## Current version status

**V1.0 · Internal demo** · Reviewed main commit `60917ed`. No release tag was found. [Project status](https://github.com/thiendpl27/SLA-Request-Management/blob/caa9d2103dec98e1e014a297053c9cd2870fe841/PROJECT_STATUS.md) · [Feature evidence matrix](https://github.com/thiendpl27/SLA-Request-Management/blob/caa9d2103dec98e1e014a297053c9cd2870fe841/docs/FEATURE_STATUS.md) · [Version review](https://github.com/thiendpl27/SLA-Request-Management/blob/caa9d2103dec98e1e014a297053c9cd2870fe841/docs/VERSION_REVIEW.md)

## Known limitations

Native Windows, offline installation, official forms and LAN operation need independent validation. Before deployment, validate the upgrade procedure with a disposable copy of the installation. [Open issues and mitigations](https://github.com/thiendpl27/SLA-Request-Management/blob/caa9d2103dec98e1e014a297053c9cd2870fe841/docs/KNOWN_ISSUES.md)

## Development roadmap

Proposed acceptance sequence, subject to approval.

1. Confirm draft visibility, processing rules and workbook requirements with the process owner.
2. Test approved templates, native Windows installation, offline startup and recovery.
3. Obtain an IT decision on hosting and transport before introducing shared access.

## License and usage

This private repository contains no project license grant. Obtain authorization before redistribution. Bundled dependencies retain their own license terms.
