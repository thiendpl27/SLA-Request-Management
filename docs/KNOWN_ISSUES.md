# Known issues and operational risks

[Version review](VERSION_REVIEW.md) · [Evidence](TEST_REPORT.md) · [Administrator actions](ADMIN_GUIDE.md)

## Resolve before shared use

| Priority | Finding and evidence | Impact and recommended check |
|---|---|---|
| High | Local HTTP defaults trigger security.W004, W008, W012 and W016. | HSTS and HTTPS redirection are absent, session and CSRF cookies lack secure flags. Use fictional data until IT validates TLS termination, backend isolation and cookie behavior. |
| High | [List scope](../source/rms/requests.py) returns all rows for Admin. Only the Draft filter choice is removed. | Save a draft as User, then open All Requests across dates as Admin. Unfinished content can appear. Confirm policy before changing access. Standard users remain owner-scoped. |
| High | [Eligibility](../source/rms/exports.py) accepts only pending requests without any source. Completion and the backend start action remove eligibility. | Complete a pending test request before export and it disappears from the queue. Export first if a file is required. Agree on recovery handling with process owners. |
| High | Legacy portable [network configuration](../source/rms/network.py) may still request a second interface. Host controls are absent from Settings. | Review prior configuration and actual listeners before restarting a copied installation. The source recovery tool does not include this legacy file. |
| High | Local registration grants the first account Admin. Login throttling uses process-local cache and client address. | Restrict local machine access and initialize the first operator under supervision. Review reverse-proxy addressing, restart behavior and account policy before sharing. |

## Workflow and reliability

- **Demo photo gap.** [Seed creation](../source/rms/management/commands/demo.py) writes PR items outside form validation. Some submitted examples lack required photos. [Row computation](../source/rms/excel.py) does not independently require the image. Use fresh submissions for photo testing. Decide how to handle legacy lines before enforcing a publication rule.
- **Filter mismatch.** Request lists use creation dates. Daily Export uses submission dates but shows creation dates. A draft submitted later can seem missing. Use the full pending queue and match IDs. Invalid request filter forms skip filtering within the authorized scope.
- **Admin owner editing.** The detail view hides pending Edit for Admin owners, while the endpoint permits an otherwise eligible owner. Confirm the intended rule. The backend start action also lacks the version comparison used by completion and rejection.
- **Catalog identity.** Application-level matching cannot guarantee uniqueness for direct database writes. Incomplete identifiers depend on the name. Review historical duplicates manually. MR request images and MR master photos do not populate one another automatically.
- **File consistency.** Database rollback cannot undo every file write. Interrupted publication, unused template uploads or replaced images can leave unreferenced files. Deleting files outside the application can break snapshots or history. Reconcile references on a protected copy before cleanup.
- **Capacity and recovery.** SQLite serializes writers. Workbook processing can hold a transaction. Forms accept up to 100 lines. Lists lack pagination and SQLite case matching can vary for non-ASCII text. The source server accepts request bodies up to 32 MiB, so several individually valid images may exceed the total. No production load target or retention policy was verified. Stop writers for backup.
- **Restricted workbooks.** Actual approved templates were unavailable. Existing drawings, formulas, data and footers may prevent registration. The application does not provide a native Excel layout preview.
- **Release evidence.** Offline wheels are separate from the repository. Native launcher binaries differ from the rebuild. Windows signing, runtime patch review, supported browser testing and native restore remain open.

## Deliberate scope differences

Whole-request selection replaced the original line merge concept. There are no duplicate prompts, partial merges, undo-merge controls, submission cancellation, separate daily totals or detailed source browser in history. Do not treat their absence as authorization to add them.
