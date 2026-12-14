# Administrator guide

[Home](../README.md) · [Excel workflow](EXCEL_TEMPLATE_MAPPING.md) · [Backup and upgrade](DEPLOYMENT_GUIDE.md)

## Review requests

**New Request** counts pending work across dates. Open **All Requests** and filter by request code, employee, team, type, state or creation date. Other employees' drafts remain private. Use **My drafts** for your own unfinished work.

On upgrade, existing requests are renumbered by creation order within PR and MR. The first saved request of each type is 00001. Codes are shared across employees and assigned on first save, including drafts. Existing links and export records retain their internal references. Earlier documents may show old codes.

Open a row to review the specifications, image, quantity and purpose. Viewing alone leaves the state unchanged.

| Decision | Action | Result |
|---|---|---|
| Send to purchasing or materials staff | Export pending requests of one type in **Daily Export**. | In Progress. Employees can no longer edit the request. |
| Finish the work | Choose **Mark as Complete**. Confirm separately if no workbook exists. | Completed. The request leaves the export queue. |
| Decline a purchase or material request | Choose **Reject** and confirm while Pending or In Progress. | Rejected. Previous exports remain intact. |

If a workbook is required, export before completing. Retrieve earlier files by filename or time range in **Export History**. The default range starts at 08:00 today. Before then use **All time** or select another range.

## Maintain shared data

- **Equipment Database** uses model and brand to find existing devices. Missing identifiers also require a name comparison. Check existing records before adding a device.
- **Material Database** uses a unique text number. Product Model identifies the product that uses the material. New entries start active. Use the status switch to change availability. Images are optional.
- **User Management** lets administrators create accounts, edit department and team, assign roles and deactivate accounts. Keep at least one active administrator. Enter a temporary password to reset access and leave it blank for ordinary edits.

Shared changes affect future lookups. Existing request lines retain their specifications and photo references. Keep historical files when upgrading.
