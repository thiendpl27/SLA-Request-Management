# Administrator guide

[Home](../README.md) · [Excel workflow](EXCEL_TEMPLATE_MAPPING.md) · [Backup and upgrade](DEPLOYMENT_GUIDE.md)

## Review requests

**New Request** counts pending work across dates. Open **All Requests** and filter by request code, employee, team, type or state. Other employees' drafts remain private. Use **My drafts** for your own unfinished work.

PR and MR have independent sequences shared across employees. Only successful submissions receive a number, in server transaction order. Upgrading from the previous numbered-draft build removes draft numbers and preserves submitted codes. Gaps below existing codes remain.

Open a row to review the specifications, image, quantity and purpose. Viewing alone leaves the state unchanged. Use Excel Export beside Mark as Complete to review this request’s eligible items.

| Decision | Action | Result |
|---|---|---|
| Send to purchasing or materials staff | Export pending requests of one type in **Excel Export**. | In Progress. Employees can no longer edit the request. |
| Finish the work | Choose **Mark as Complete**. Confirm separately if no workbook exists. | Completed. The request leaves the export queue. |
| Decline a purchase or material request | Choose **Reject** and confirm while Pending or In Progress. | Rejected. Previous exports remain intact. |

If a workbook is required, export before completing. Retrieve earlier files by filename or time range in **Export History**. The default range starts at 08:00 today. Before then use **All time** or select another range.

## Maintain shared data

- **Equipment Database** uses model and brand to find existing devices. Missing identifiers also require a name comparison. Check existing records before adding a device.
- **Material Database** uses a unique text number. Product Model identifies the product that uses the material. New entries start active. Use the status switch to change availability. Images are optional.
- **User Management** lets administrators create accounts, edit department and team, assign roles and deactivate accounts. Keep at least one active administrator. Enter a temporary password to reset access and leave it blank for ordinary edits.

Shared changes affect future lookups. Existing request lines retain their specifications and photo references. Keep historical files when upgrading.
