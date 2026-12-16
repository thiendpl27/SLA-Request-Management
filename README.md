![SLA RMS — Purchase requests, material requisitions and Excel export](docs/assets/banner.svg)

# SLA RMS v2.0

Create purchase and material requests, reuse catalog data and track each request through completion. Administrators can review requests and export selected items to Excel.

**[Download for Windows x64](https://github.com/thiendpl27/SLA-Request-Management/blob/main/download/SLA_RMS_v2.0_Windows_x64.zip?raw=true)** · [SHA-256](download/SHA256SUMS.txt) · [Release notes](CHANGELOG.md) · [Upgrade and backup](docs/DEPLOYMENT_GUIDE.md)

## Operation Manual

- [Complete SLA RMS SOP – PDF](docs/sop/SLA_RMS_Standard_Operating_Procedure.pdf)
- [Complete SLA RMS SOP – Word](docs/sop/SLA_RMS_Standard_Operating_Procedure.docx)

## Get started

1. Extract the entire ZIP into a writable folder. Keep `_internal` beside `SLA_RMS.exe`.
2. Run `SLA_RMS.exe`. The browser opens automatically. The default address is `http://127.0.0.1:2707/`.
3. Choose **Create account** on first use. The first account becomes Admin. Use **Sign In** for an existing installation.
4. Close the server terminal to stop the application. Closing the browser leaves it running.

> **Updating an existing installation?** Stop and back up the old installation first. Follow the [upgrade steps](docs/DEPLOYMENT_GUIDE.md#upgrade-from-v10-or-v11) before opening the new executable.

## LAN access

Open `LAN_Config.ini` beside the EXE and change `Mode = Localhost` to `Mode = LAN`. Run the app. After the first local Admin is created, LAN starts automatically. Copy **SHARE THIS LINK** from the server terminal. If several adapters are detected, [choose the Host IPv4](docs/DEPLOYMENT_GUIDE.md#network-boundary). Keep the Host awake. Use test data only on a trusted network because HTTP is unencrypted.

## Workspaces

| Workspace | What you can do |
|---|---|
| [Employee](docs/USER_GUIDE.md) | Search equipment, request materials, save drafts and track status. |
| [Administrator](docs/ADMIN_GUIDE.md) | Manage accounts and catalogs, process requests and retrieve exports. |
| [Excel](docs/EXCEL_TEMPLATE_MAPPING.md) | Configure templates and optionally combine matching rows without changing original requests. |

<details>
<summary>View the dashboard</summary>

![Personal dashboard with recent requests and status counts](docs/assets/screenshots/dashboard.png)

</details>

The portable demo runs locally with English, Vietnamese and Simplified Chinese interfaces. Use test data over HTTP. Native Windows and company template acceptance remain pending.

[Developer setup](docs/ARCHITECTURE.md) · [Source code](source/) · [Windows packaging](source/packaging_windows/)
