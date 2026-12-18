# Excel templates and export

[Home](../README.md) · [Administrator guide](ADMIN_GUIDE.md)

## Register a template

Only Admin can change templates. In **System Settings**, download the current file and keep a copy. Select the correct request type and upload a blank `.xlsx` of up to 20 MB. Use visible headings in one row. Remove sample data, formulas, embedded objects, drawings, macros and external links. Keep the output area free of merged cells and footers.

Choose **Inspect**, check the worksheet and header row, then confirm the first data row and each column. Complete activation within 30 minutes. Excel Export uses the most recently activated version for the selected type. To revert, register a saved copy again.

## Demonstration column order

All three demo workbooks use row 2 for headers and row 3 for the first item. Custom coordinates come from the confirmed mapping.

| Column | Purchasing or MRO | Material Request |
|---|---|---|
| A | Item number | Item number |
| B | Category | Material Number as text |
| C | Model | Material Name |
| D | Brand | Product Model |
| E | Item Name | Specification |
| F | Specification | Quantity |
| G | Reference image | — |
| H | Quantity | — |
| I | Unit | — |
| J | Remarks | — |
| K | RFQ Date | — |

Purpose, employee details and optional material images stay in the application. Verify actual company templates and print layout separately.

## Export individual items

1. In **Excel Export**, choose a request type. All dates are included. Select **Purchasing** or **MRO** for each purchase item to include. After MRO the item remains eligible only for Purchasing. Select whole requests for materials.
2. Open **Excel Preview** and check each source and quantity. Each item gets a separate row, even for identical products. Choose **Edit** to change the selection.
3. Choose **Export Excel**. The server checks the signed preview, operator, template and request versions again. Preview tickets expire after 15 minutes. Refresh changed or expired selections.
4. Download each destination workbook from **Export History**. The original quantities remain on each request. Retrieve the stored file to avoid a second export.

![Separate rows in Excel Preview](assets/screenshots/excel-preview.png)

The Category selector displays English and Chinese labels. Workbooks contain the IM code. After exporting, verify the item, quantity, unit and image against the request.
