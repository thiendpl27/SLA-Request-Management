# V1.0 feature evidence matrix

[Original acceptance scope](../source/docs/REQUIREMENTS.md) · [Test evidence](TEST_REPORT.md) · [Issues](KNOWN_ISSUES.md)

The classifications describe observable scope on the reviewed revision. A passed test applies to the named behavior in the review environment. A deferred or superseded requirement remains visible here for traceability.

| Feature | Classification | Evidence or gap |
|---|---|---|
| Employee ID sign-in, password hashing, session restrictions, CSRF and throttling | Implemented and Tested | Account and core tests |
| Local first Admin, subsequent User and remote enrollment restriction | Implemented and Tested | Local account tests |
| Account changes, password reset, active roles and last Admin guard | Implemented and Tested | Account form, temporary password and last Admin tests |
| Personal counts, status links and recent requests | Implemented and Tested | Dashboard tests and browser |
| Admin pending, processing, completion and catalog cards | Implemented and Tested | Dashboard assertions and annotated capture |
| Original daily reporting and exported-today indicators | Partially Implemented | Recent export flags and overall counts exist, dedicated daily totals absent |
| Search by text, dates, kind, employee, team and status | Implemented and Tested | Lists, filters and dashboard routes |
| Admin draft separation | Partially Implemented | Dashboard and dropdown exclude drafts, general scope includes them |
| PR search, field population, photos, RFQ defaults, multi-line review | Implemented and Tested | Form, upload and Playwright checks |
| MR exact lookup, first use, text numbers and optional photos | Implemented and Tested | Core tests and generated workbook |
| Equipment matching and master reuse | Implemented and Tested | Identity and concurrent equipment tests |
| Material Product Model, automatic active state, Admin toggle and image | Implemented and Tested | Material catalog tests |
| Historical item snapshots and protected file access | Implemented and Tested | Specification and photo assertions |
| Draft save, edit, owner deletion and pending corrections | Implemented and Tested | Owner, draft, lock and concurrent tests |
| User cancellation or submitted deletion | Not Implemented | Intentionally excluded, state transitions deny it |
| Admin view, completion and PR rejection before or after export | Implemented and Tested | Rejection suite and browser |
| Standalone start-processing control | Partially Implemented | Backend transition exists without a detail button |
| Daily whole-request selection, prior days and kind separation | Implemented and Tested | Pending selection tests |
| Per-line export selection, duplicate suggestions and merge controls | Not Implemented | Superseded by whole-request grouping. Group payloads rejected. |
| PR and MR generation, images, text cells and preview invalidation | Implemented and Tested | Core tests and both downloaded workbooks |
| Versioned upload, activation, template download and failure protection | Implemented and Tested | Template tests and browser |
| Duplicate export prevention and source records | Implemented and Tested | Unique link and concurrent publication tests |
| History time and filename search and repeat download | Implemented and Tested | History tests and browser |
| Detailed batch operator and item trace screen | Partially Implemented | Database records exist, compact list only |
| Audit event completeness and retention | Implemented but Not Fully Tested | Source inspection and selected assertions, no exhaustive audit review |
| Language switching, themes and responsive forms | Implemented and Tested | Language tests and Chromium widths |
| Complete translations and physical device usability | Implemented but Not Fully Tested | Some messages remain in English, limited viewport sampling |
| Offline static assets | Implemented and Tested | External browser requests blocked in smoke run |
| Linux source startup, SQLite migration, backup and clean restore | Implemented and Tested | CLI and automated checks |
| Portable ZIP generation | Implemented and Tested | Linux cross-build and archive checks |
| Windows 10/11 launchers, BAT setup, recovery and disconnected installation | Pending External Verification | Native machine required |
| Managed Edge and Chrome compatibility | Pending External Verification | Chromium on Linux only |
| LAN access and approved HTTPS hosting | Pending External Verification | LAN source entry point exists, TLS infrastructure external |
| Official workbook compatibility and printing | Pending External Verification | Demonstration sheets only |

[Back to the product overview](../README.md)
