# Administrator guide

[Home](../README.md) · [Excel workflow](EXCEL_TEMPLATE_MAPPING.md) · [Backup and upgrade](DEPLOYMENT_GUIDE.md)

## Start a shift

Check **System Settings** for the current LAN link. Only an Admin on the Host can change the IP selection and port. Restart after saving. See the [quick start slides](sop/SLA_RMS_Quick_Start.pptx).

## Review requests

**New Request** counts pending work across dates. Open **All Requests** and filter by request code, employee, team, type or state. Other employees' drafts remain private. Use **My drafts** for your own unfinished work.

PR and MR have independent sequences shared across employees. Only successful submissions receive a number, in server transaction order. Upgrading from the previous numbered-draft build removes draft numbers and preserves submitted codes. Gaps below existing codes remain.

Open a row to review the specifications, image, quantity and purpose. Viewing alone leaves the state unchanged. Use Excel Export beside Mark as Complete to review this request’s eligible items.

| Decision | Action | Result |
|---|---|---|
| Send to purchasing or materials staff | Export pending requests of one type in **Excel Export**. | In Progress. Employees can no longer edit the request. |
| Finish the work | Choose **Mark as Complete**. Confirm separately if no workbook exists. | Completed. The request leaves the export queue. |
| Decline a purchase or material request | Choose **Reject** and confirm while Pending or In Progress. | Rejected. Previous exports remain intact. |

Use **Send comment** to ask for corrections before export. Rejection also alerts the requester, even without a comment. If a workbook is required, export before completing. Retrieve earlier files by filename or time range in **Export History**. The default range starts at 08:00 today. Before then use **All time** or select another range.

## Maintain shared data

In either database, employees and administrators select the pencil beside **Current Stock**, enter the count and choose **Save**. Only administrators can choose **Delete** and confirm removal. Existing requests keep their details. Check the physical count and unit first. Other catalog changes require Admin access. The same bilingual category list appears on Purchase Request and the equipment form. Excel receives only the IM code.


- **Equipment Database** uses model and brand to find existing devices. Missing identifiers also require a name comparison. Check existing records before adding a device.
- **Material Database** uses a unique text number. Product Model identifies the product that uses the material. Images are optional. Deleted material numbers remain reserved for historical requests.
- **User Management** lets administrators create accounts, edit department and team, assign roles and deactivate accounts. Keep at least one active administrator. Enter a temporary password to reset access and leave it blank for ordinary edits.

Shared changes affect future lookups. Existing request lines retain their specifications and photo references. Keep historical files when upgrading.
