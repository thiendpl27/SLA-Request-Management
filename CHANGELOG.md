# Release notes

## v2.0

- Track current stock in both catalogs. Blank quantities mean stock has not been counted. Admins can remove equipment while preserving historical requests.
- Notify employees about unread administrator comments. Show requests and eligible export items across all dates.
- Select a purchase category from IM01–IM11. RFQ dates follow the request creation date.
- Count each item exported to either MRO or Purchasing and distinguish partial exports.
- Back up the complete installation before upgrading. See the [upgrade guide](docs/DEPLOYMENT_GUIDE.md#upgrade-from-v10-or-v11).

## v1.1
- Enable optional LAN sharing in `LAN_Config.ini`. The default stays local.
- Drafts receive a number only on submission. Existing submitted codes from the separate PR and MR sequences are preserved.
- Route individual purchase items to Purchasing or MRO. Each item can go to MRO once before Purchasing.

- **Back up before upgrading.** PR and MR now have separate sequences. Existing requests are renumbered within each type. Earlier documents may show different codes.
- My drafts lists personal drafts for both request types. Administrators can reject material requests. Material actions and direct quantity entry match the purchase workflow.

- Changing a device model, brand or material number clears the previous image. Inactive materials display a warning during lookup.
- Draft deletion checks the current revision. Administrators see submitted requests in All Requests and can open their own drafts separately.
- A full request code matches both the type and number. Request and catalog lists show up to 50 records per page.
- Daily Export shows the submission date. Completing a request without an export requires confirmation.
- Excel Preview supports optional row consolidation and undo. Each exported row retains its original item references.
- The portable application ignores legacy LAN addresses and verifies a backup before updating an existing installation from a different build.
- The Windows ZIP and SHA-256 checksum are available in [download/](download/) and on the `downloads/windows` branch.

## v1.0

Initial internal evaluation with employee sign-in, purchase and material requests, master data, Excel templates and export history.

[Preserved v1.0 source and package](https://github.com/thiendpl27/SLA-Request-Management/tree/backup/v1.0-a07997a)
