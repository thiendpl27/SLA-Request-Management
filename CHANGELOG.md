# Changelog

SLA RMS began as a local request tracker in v1.0. Version 1.1 introduced shared access and separate purchasing workflows. Version 2.0 adds stock tracking, employee notifications and automatic LAN setup for the Windows host.

[Windows download](download/) · [Upgrade and backup](docs/DEPLOYMENT_GUIDE.md) · [Operation manual](docs/sop/SLA_RMS_Quick_Start.pptx)

## v2.0 — Shared inventory and request tracking

### Changes for existing installations

- **Windows hosts share automatically.** Once an active administrator exists, the application selects a private IPv4 address. The old LAN configuration file is no longer used. A local administrator can select the address and port in **System Settings**.
- **Employees can update Current Stock** on active equipment and materials. Other master fields remain under administrator control. The system records who changed each quantity.
- **Excel Export replaces Daily Export.** Each item keeps a separate row in new workbooks. Existing files remain available in Export History.

### Training

- The English [quick start slides](docs/sop/SLA_RMS_Quick_Start.pptx) cover employee and administrator tasks.

### Employee workspace

- Review highlights missing fields before submission so employees can finish the form without losing their entries. Incomplete requests can still be saved as drafts.
- Purchase and equipment forms show English and Chinese labels for IM01–IM11 and derive the RFQ date from the creation date.
- A red dot marks unread comments and rejections. Opening the affected request clears its indicator. Only unexported Pending requests remain editable after submission.
- Returning employees with a valid session go directly to Dashboard. Signing out ends the session.

### Administration

- Review requests and eligible export items across all dates. Open Excel Export from a request to see only its eligible items.
- Export coverage counts each item sent to MRO or Purchasing. A request with uncovered items shows Partially Exported. A second destination is optional.
- Administrators can delete equipment and materials without changing previous requests. Both roles use the pencil beside Current Stock. Catalogs no longer display a status column or filter. Blank stock means uncounted. Zero means none on hand.

**Upgrade guidance.** Stop the old host and preserve a complete copy before switching builds. Test access from a second device. The portable server uses unencrypted HTTP, so restrict access to a trusted test network and use demonstration data.

## v1.1 — Team access and purchasing workflows

- Introduced optional LAN access on a single Windows host, with local access as the default for this version.
- Separated purchase and material numbering. Later v1.1 builds assigned numbers on submission and kept drafts private in My drafts.
- Added item-level selection for MRO and Purchasing, manual consolidation in Excel Preview and confirmation before completing unexported work.
- Added material rejection, inactive-material warnings and revision checks for draft deletion. Changing an item’s identity cleared the previous image.

**Historical reference.** Moving from shared numbering to independent PR and MR sequences changed some legacy codes. Earlier workbooks may show the original identifiers.

## v1.0 — Initial internal evaluation

The first version supported employee sign-in, purchase and material requests, shared catalogs, Excel templates and export history.

[View the archived v1.0 source and package](https://github.com/thiendpl27/SLA-Request-Management/tree/backup/v1.0-a07997a)
