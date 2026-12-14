# User guide

[Overview](../README.md) · [Role matrix](../README.md#role-based-access-control) · [Feature status](FEATURE_STATUS.md)

## Sign in and protect your session

![Employee sign-in on the local demonstration host](assets/screenshots/01-login.png)

1. Open the address provided by your operator. Use your unique Employee ID and password. A display name alone cannot sign you in.
2. Replace a temporary password in **My Profile**. The application redirects other protected pages there until you finish. If locked out, ask an administrator for a reset.
3. Select English, Vietnamese or Simplified Chinese and the preferred theme. Use **Logout** on shared devices. Closing a tab leaves session cookies available to the browser.

![Profile and password controls](assets/screenshots/30-profile.png)

Local enrollment can appear on the host. The first account is an administrator. Later registrations are Users. Ask the operator before initializing an empty installation. Disabled accounts cannot sign in.

## Plan the day

![User totals, open work and recent activity](assets/screenshots/02-user-dashboard.png)

Use **Total Requests** for the complete personal queue. **Draft** means unfinished work. **Pending** means submitted. **In Progress** indicates processing has started. **Completed** is a final state. A rejection appears in the list and detail. Click a count to open its queue across dates. Recent Requests lists the eight most recently updated entries, so an older submission can reappear after a change.

## Purchase request

Use a PR when the team needs to buy equipment. Both roles can create one. The following example orders components for a test fixture.

![Empty purchase form with database search above the item](assets/screenshots/03-purchase-request.png)

1. Choose **Purchase Request**. Type `cool` under **Search Equipment Database**. Up to 15 active records can appear. Only names containing the query qualify. A match in the specification alone will not appear.
2. Select **Cooling Fan**. Check that the copied model AX-42 and image match the device. Edit request-specific fields as necessary. Changing model or brand can select a different master on submission.

![Matching equipment names returned for cool](assets/screenshots/04-equipment-search.png)
![Cooling Fan with copied specifications and reference image](assets/screenshots/05-equipment-autofill.png)

| Field | Submission rule and use |
|---|---|
| Item No. | Generated from line order for export |
| Category | Required equipment class |
| Model and Brand | Device identity, optional with N/A fallback matching |
| Item Name | Required descriptive name, up to 160 characters |
| Specification | Required technical details, up to 2,000 characters |
| Reference Image / Drawing | One available photo per line, reused or uploaded |
| Required Quantity | Positive decimal, up to three fractional digits |
| Unit | Required, for example pcs |
| Remarks | Optional purchasing note, up to 500 characters |
| RFQ Date | Defaults to the current local day for new lines, editable and optional |
| Purpose of Use | Required justification on each submitted line, up to 500 characters |

3. Enter **4 pcs** for **Cooling test station**. Use **Add New Equipment** to append a line. For an uncatalogued Limit Sensor, enter the description, quantity 2, unit and purpose manually. Upload a JPEG or PNG up to 5 MiB and 12 megapixels. Check the preview under the file field.
4. Use **Remove** for an unwanted line. Save a draft to return later or choose **Review**. Inspect every line, then submit. Saving an unfinished draft does not register a new product.

![Second purchase line for a manually entered limit sensor](assets/screenshots/06-new-equipment.png)
![Review of fan and sensor quantities before submission](assets/screenshots/07-request-review.png)
![Submitted purchase request with a pending status](assets/screenshots/31-submitted.png)

**Expected result** — One pending request contains both lines. A new identity becomes reusable on submission. The original catalog specification remains available for future orders. If a selected image is unavailable, supply another before submission.

## Material request

Use an MR to requisition identified material. Both roles can create one. The UI calls this **Material Request**.

![Blank requisition with Product Model and Material Number](assets/screenshots/08-material-requisition.png)

1. Enter the full **Material Number**. Keep leading zeros. The form looks for the exact active number. A partial code such as `000` does not select `0003`.
2. If the number is new, verify it before entering Material Name, Product Model and Specification manually. Submission creates the shared record. For an inactive code, ask an administrator to review it.
3. On subsequent requests enter the same number. Confirm the populated description. For `0003`, enter **12** and **Assembly trial**. Quantity must be positive. Purpose, name, number, model and specification are required for submission. A line image is optional. An MR catalog photo is separate from the request upload.
4. Add more lines as needed. Review and submit, or save a draft. Confirm the code and quantities on the pending detail. Text storage and Excel string cells preserve leading zeros.

| Before the complete code | After exact match and quantity entry |
|---|---|
| ![Partial material number without an exact match](assets/screenshots/09-material-search.png) | ![FPC Cable populated for 0003 with quantity 12](assets/screenshots/10-material-autofill.png) |

## My Requests

![Personal request list filtered across dates](assets/screenshots/11-my-requests.png)

1. Start with today's creation date. Expand the dates or choose **All time** for older records.
2. Filter by type and status. Search the numeric ID, item name, material number or model. Pair an ID with the kind filter when necessary.
3. Open the request. Compare the status with the table below before taking action.

| State | What you can do | Actual detail |
|---|---|---|
| Draft | Edit, save again, submit or confirm **Delete draft**. Only your own draft can be deleted. | [Draft](assets/screenshots/12-draft-request.png) |
| Pending | Edit your own before processing and before any export. You cannot revert to draft. | [Editable request](assets/screenshots/13-pending-request.png) |
| In Progress | Inspect only. An export source also locks a request independently of status. | [Locked request](assets/screenshots/14-read-only-request.png) |
| Completed | Read the recorded lines. | [Completed](assets/screenshots/28-completed.png) |
| Rejected | Read the PR decision. No reason field is supplied. | [Rejected](assets/screenshots/29-rejected.png) |

Users never have a delete or cancel action after submission. A User cannot open another employee's request, even by entering its URL. If someone processed your request while you were editing, reload and check the latest version. Contact the administrator for a correction to locked work.

[Administrator guide](ADMIN_GUIDE.md) · [Known issues](KNOWN_ISSUES.md)
