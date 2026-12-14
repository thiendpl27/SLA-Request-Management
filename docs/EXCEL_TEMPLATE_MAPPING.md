# From template to workbook

[Admin guide](ADMIN_GUIDE.md) · [Source mapping](../source/rms/excel.py) · [Export eligibility](../source/rms/exports.py)

## Configure one template per request kind

Only Admin can register or download templates. For a local evaluation, `python manage.py demo_templates` generates demonstration files. The full demo command already supplies these. The portable launcher initializes demonstration templates on a fresh installation. Neither example establishes company compatibility.

1. Download the current file in **System Settings**. Keep a trusted copy. Prepare a blank .xlsx with visible text headers and room for data.
2. Choose PR or MR, upload the file and inspect the proposed sheet and header. The candidate row needs at least as many text headers as mapped fields and at most 256. Suggestions use normalized labels and aliases. Resolve ambiguous matches manually.
3. Select a separate populated header column for each field. Enter the first data row after the header, at most row 10,000. Ensure there are no merged cells, data or footers extending into the output area. Set column widths and the first line height to allow for photos.
4. Activate within the signed 30-minute upload window. The latest registered primary key for each kind wins. Download it again and test with fictional requests. A rejected replacement leaves the previous version current.

The upload limit is 20,000,000 bytes with an expanded limit of 80,000,000. Formula cells, macros, external workbook links, embedded drawings and several other package components are restricted. Use trusted files. A changed SHA-256 digest prevents generation with a silently replaced file.

## Demonstration coordinates

Both sheets use header row 2 and data beginning at row 3. The coordinates below describe the generated examples. Custom templates use the stored map.

| Column | DEMO PR | DEMO MR |
|---|---|---|
| A | Sequential item number | Sequential item number |
| B | Category | Material Number as text |
| C | Equipment model | Material Name |
| D | Brand | Product Model |
| E | Item Name | Specification |
| F | Specification | Quantity |
| G | Reference image anchored at cell | — |
| H | Required Quantity | — |
| I | Unit | — |
| J | Remarks | — |
| K | RFQ Date | — |

The exporter copies available row styling, scales purchase images to fit and applies a date format. A missing recognized date format falls back to `yyyy-mm-dd`. Purpose, employee, request code and MR image are outside both output maps. The preview source references remain internal.

## Select and preview

Select one type and a submission-date range. The listing shows creation dates, which can be earlier than submission. Use the all-pending shortcut for older work. Select complete requests and click **Excel Preview**. The server orders lines by request and item ID.

![Purchase batch selection before preview](assets/screenshots/35-purchase-batch.png)
![Purchase preview with sources and technical fields](assets/screenshots/36-purchase-preview.png)
![Three material request sources before generating the workbook](assets/screenshots/23-excel-preview.png)

Inspect the names, repeated codes, units and quantities. The system has no merge selector. The signed preview binds the operator, template, request IDs, item IDs and request versions for 15 minutes. If a request changes, becomes ineligible or the template changes, refresh and preview again.

## Generate and reconcile

Confirm generation and open History. Download each demonstration workbook. These two browser captures render actual cell values and image anchors read from the generated files with openpyxl. They do not show native Excel print layout.

![MR worksheet readback retaining 0003 and separate quantities 20, 30 and 50](assets/screenshots/38-material-workbook.png)
![PR worksheet readback with three image anchors and mapped fields](assets/screenshots/39-purchase-workbook.png)

Check **B3** as the string `0003` and **F3:F5** as 20, 30 and 50. Each row has a different source. The PR file contains three anchored images. Export records the operator and template, moves pending work into processing and prevents a second export. Re-download instead of resubmitting. For missing files or publication failures, see [recovery risks](KNOWN_ISSUES.md).
