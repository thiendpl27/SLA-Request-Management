# Excel templates and export

[Home](../README.md) · [Administrator guide](ADMIN_GUIDE.md)

## Register a template

Only Admin can change templates. In **System Settings**, download the current file and keep a copy. Select the correct request type and upload a blank `.xlsx` of up to 20 MB. Use visible headings in one row. Remove sample data, formulas, embedded objects, drawings, macros and external links. Keep the output area free of merged cells and footers.

Choose **Inspect**, check the worksheet and header row, then confirm the first data row and each column. Complete activation within 30 minutes. Daily Export uses the most recently activated version for the selected type. To revert, register a saved copy again.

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

## Export and combine rows

1. In **Daily Export**, choose one type and submission dates. For purchase items select **Purchasing** directly or **MRO** to request a quotation. Leave other lines blank. After MRO the line remains eligible only for Purchasing. Use **All time** for older submissions. Material requests are still exported as complete requests. Open **Excel Preview**.
2. Leave rows separate by default. To add quantities, select two or more ungrouped lines in the same destination with identical mapped values except quantity and position. A different unit, specification, image reference, remark or RFQ date prevents a merge.
3. Choose **Merge Selected** and check the source references. **Undo last merge** reverses one group. For quantities 20, 30 and 50, merging the first two yields 50 and 50. Selecting all three together yields 100.
4. Choose **Export Excel**. The server checks the signed preview, operator, template and request versions again. Preview tickets expire after 15 minutes. Refresh changed or expired selections.
5. Download each destination workbook from **Export History**. The original quantities remain on each request. Retrieve the stored file to avoid a second export.

![Excel Preview with a partial merge and individual source quantities](assets/screenshots/excel-preview.png)
