# Original V1.0 acceptance scope

These requirements describe the baseline, including superseded requirements. Compare them with the [current feature matrix](../../docs/FEATURE_STATUS.md).

- Support Windows 10/11 x64, Edge or Chrome, approved LAN operation, offline installation and English and Vietnamese interfaces.
- Authenticate unique employee IDs using hashed passwords, throttling, sessions and CSRF protection. Support two roles, local host registration, Admin account maintenance, resets and protection of the last administrator.
- Provide personal state counts, Admin daily and catalog statistics, export indicators and filters by date, type, state, employee, team, content and ID.
- Capture equipment identity, specifications, photo, quantity, unit, remarks and RFQ. Preserve leading zeros in material numbers and record material name, model, specification and quantity. Every line has a purpose.
- Support lookup, editable copies, multi-line review, creation of new masters only at submission and historical snapshots including images. Admin controls shared values and availability.
- Restrict draft editing and deletion to owners. Allow corrections before processing or export. Prevent duplicate submission, stale overwrites, cancellation and deletion after submission. Viewing must leave status unchanged.
- Original export design called for unexported line selection across dates, separate kinds, duplicate suggestions, optional partial merges and undo without mixing units or modifying requests. Retain sources, preview and record only successful output. Start processing on publication.
- Use versioned workbook copies, sequential numbering, images, expanding rows, separated demo templates, authorized history and downloads. Reject unsafe files and formulas.
- Audit changes without secrets. Back up databases, files and configuration. Verify Windows and LAN before release.

Excluded scope includes ERP integration, cloud operation, native mobile apps, AI, OCR, notifications, approval chains, cancellation, suppliers, payments, inventory, budgets, automatic ordering and advanced analytics.
