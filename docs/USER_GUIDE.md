# Employee guide

[Home](../README.md) · [Administrator guide](ADMIN_GUIDE.md)

Sign in with your Employee ID. Replace a temporary password in **My Profile**. Choose a language and light or dark mode in the header. On a shared computer, use **Logout** before leaving.

Returning with a valid session opens Dashboard. **Review** highlights missing information. Fill the highlighted fields and review again.

## Purchase Request

1. Search **Equipment Database** by item name. Select the matching device or enter a new one.
2. Select a bilingual Category, for example **IM01 Jigs and molds / 治具模具**. Check model, brand, item name and specification. Each submitted line needs a reference image. Changing model or brand clears the previous selection. Select the correct record again or upload a new image.
3. Enter a positive quantity, unit and purpose. Add remarks if needed. RFQ Date follows the request creation date.
4. Use **Add New Equipment** for additional lines. Choose **Save Draft** to finish later or **Review** and **Submit Request** to send.

![Cooling fan purchase request](assets/screenshots/purchase.png)

Images must be JPEG or PNG up to 5 MiB and 12 megapixels. If a large request fails, reduce the images or split the request.

## Material Request

Enter the complete Material Number, including leading zeros. An active match fills the material name, product model and specification. If the number is new, check the number and enter its details. An inactive number requires administrator assistance.

Add quantity and purpose for each line. The image is optional. Changing the number clears the old image. Review and submit. New catalog records are created only on submission. Editing a request description does not overwrite an existing shared description.

## My drafts

**Save Draft** opens **My drafts** in the sidebar, below **Material Request**. Both request types appear here, most recently updated first. Filter by request type or search by item name. Select **Edit** to continue or open the draft to review or delete a draft. Submitting assigns a request code and removes it from this list.

## My Requests

Purchase and material requests have separate sequences starting at `PR-00001` and `MR-00001`. Drafts do not reserve numbers. The server assigns numbers in successful submission order across employees.

My Requests shows all dates, newest first. Use a complete code such as `MR-00003` to narrow the result. Open a row to check each item.

| State | Available actions |
|---|---|
| Draft | Edit, submit or delete your own draft. Reload if a newer revision exists. |
| Pending | Edit your own request before processing and before any export. |
| In Progress | View only. |
| Completed or Rejected | View the final decision. Both purchase and material requests can be rejected. |

Submitted requests cannot be cancelled or deleted. Contact an administrator if a locked request needs attention.

## Stock and notifications

Select the pencil beside Current Stock on an active catalog entry. Enter the physical count and choose Save. Recheck the latest count if another person has updated the entry. A red dot by My Requests indicates a new comment or rejection. Open the marked request to clear it.
