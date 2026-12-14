# Administrator guide

[Overview](../README.md) · [User operations](USER_GUIDE.md) · [Verified feature status](FEATURE_STATUS.md)

## Review the queue

![Admin workload, catalog totals and eight recent requests](assets/screenshots/17-admin-dashboard.png)

1. Use **New Request** to see pending work across dates. **In Progress** and **Completed** open the other queues. The two catalog counts include inactive records. Recent rows carry export indicators.
2. Choose **Review Requests** or **All Requests**. Filter by created dates, employee name or ID, team, type, status or item details. Use **All time** for carryover. Drafts are excluded from dashboard totals and the Admin status menu, but can appear in the general list.
3. Open a row to inspect owner, status, quantities, purpose, specifications and photos. Opening the page leaves the request editable by an eligible owner.

![Organization request list with employee and team filters](assets/screenshots/18-all-requests.png)
![Pending purchase details with completion and rejection actions](assets/screenshots/19-request-processing.png)

## Decide and process

| Decision | Steps | Expected result |
|---|---|---|
| Needs a workbook | Leave pending. Open Daily Export, preview and generate. | In Progress, locked, source links created |
| Work is finished | Check export requirements first. Click **Mark as Complete** on pending or in-progress work. | Completed, no longer eligible for new export |
| Decline a purchase | Click **Reject** and confirm. Available before or after export while pending or in progress. | Rejected, immutable prior file retained |
| Version conflict | Reload and inspect the changed request before deciding again. | An outdated completion or rejection cannot overwrite a newer version |

There is no rejection action for MR. The separate backend start transition has no button on this page. It removes the request from pending-only export eligibility. Admins cannot edit other employees' lines.

![Previously exported request now in progress](assets/screenshots/37-after-export.png)

## Catalog maintenance

Search before adding a record. Users see active entries and can reuse them. Only administrators edit shared records directly. Changes affect future lookups. Existing line snapshots retain their original values.

![Equipment metadata, image and audit columns](assets/screenshots/15-equipment-database.png)

**Equipment** — Search the Equipment Database by field. Inspect name, category, brand, model, specification, reference image, unit and status. Use Add new or Edit. Set category and unit as well as the name and specification. Save and search again. For example, an AX-42 of the same brand with a different fan description reuses the known pair. Matching trims input and uses case-insensitive comparisons. A blank or N/A model or brand adds a name comparison. A similar name on a distinct pair may trigger a warning. Matching does not repair historical duplicates.

![Material catalog with separate Product Model and number columns](assets/screenshots/16-material-database.png)
![Admin material list showing status controls](assets/screenshots/34-material-admin.png)

**Material** — Choose Add new. Enter Product Model, unique text number, item name and specification. Optionally upload a JPEG or PNG. Save and check that it starts active. Use the Admin status switch to deactivate or reactivate the record. Search inactive records before attempting to create a replacement. For example, deactivating `0003` blocks new use without deleting old FPC Cable requests.

## Daily Export and history

Follow the [template and export walkthrough](EXCEL_TEMPLATE_MAPPING.md). A useful check for three same-code requests is to compare each quantity with its own source, even if the descriptions are identical. Download the resulting file and confirm the rows before closing the requests.

![History showing downloadable filenames and export timestamps](assets/screenshots/24-export-history.png)

1. Open **Export History**. The default window begins at 08:00 local time today and ends now. Before 08:00 choose another range or **All time**.
2. Search by filename or date and time. Click the filename to download the stored workbook. If missing, check the host backup before considering corrective action.
3. For an internal investigation use the [batch-to-request relationship](DATABASE_DESIGN.md). The compact history table displays sequence, filename and time. It omits the operator, internal batch key and individual sources.

## User Management

![Employee account search and status list](assets/screenshots/25-user-management.png)
![Create an account with employee profile, role and temporary password](assets/screenshots/33-add-user.png)

1. Search for the Employee ID. For a new technician choose **Add new**, enter a unique ID, full name, department and optional team, choose User and check active status.
2. Assign a validated temporary password. Share it privately. The employee must replace it at sign-in.
3. Edit the account to correct employee information, assign Admin duties or deactivate access. Keep at least one active Admin. Reserve Admin for operators authorized to view organization-wide work.
4. For a reset, enter a new temporary password and save. Leave it empty during ordinary profile edits. Confirm the intended account and role after saving.

## System Settings

![Current PR and MR template controls in System Settings](assets/screenshots/26-system-settings.png)

Download the current workbook for inspection. To replace it, choose a blank template for the correct kind, inspect the suggested mapping and activate after checking every column. Daily Export uses that registered version automatically. Network settings are outside this screen. See [deployment boundaries](DEPLOYMENT_GUIDE.md).
