# SLA RMS · V1.0 version review

**Disposition** — Suitable for controlled local evaluation using fictional data. Shared production operation has open acceptance gates. This documentation revision leaves the displayed version, domain behavior and download unchanged.

## Baseline and scope

| Check | Observation |
|---|---|
| Repository | Private SLA-Request-Management. Main was the only remote branch observed before review. No Git release tag was present. |
| Reviewed revision | `60917ed53c70cdbf9b4efdd62e9f7cc5eec55a8f`, Product Model layout, new material default and Admin active switch |
| History | Earlier inspected changes include `940fd19` for the source snapshot and `792f85a` for local documentation. The review branch is `docs/verified-v1-review`. |
| Version evidence | Application shell and packaged guide identify V1.0. No version or release tag created. |
| Inventory | 114 tracked paths at baseline, including the root README, portable ZIP and source tree. No tracked AGENTS.md, PROJECT_STATUS.md or project license found. |
| Requirements | Reviewed the original [acceptance scope](../source/docs/REQUIREMENTS.md), [implementation plan](../source/IMPLEMENTATION_PLAN.md), [changelog](../source/docs/CHANGELOG.md), design notes, existing guides and packaging instructions against code and running behavior. |

## Engineering findings

- **Identity and access.** The custom User model delegates password verification to attached stores. Access middleware, owner filtering and Admin checks serve different purposes. Account tests cover temporary credentials, role changes, first enrollment and lockout protection. Admin draft visibility remains broader than the dashboard suggests.
- **Forms and client behavior.** PR lookup is name-based. MR lookup uses an exact text key. Photos, per-line purpose, positive quantities and draft exceptions are enforced separately. The responsive form checks cover four widths. The application uses local assets and server-rendered pages.
- **Persistence.** Request token uniqueness, optimistic editing, protected references, line snapshots and export source uniqueness protect against duplicate work. A copied photo remains a file reference. Requester display details can change with the profile.
- **Processing.** Opening details does not begin work. The interface offers completion and PR rejection. Publication starts processing. An independent start endpoint remains. Both starting and completing before export can strand work outside the export queue.
- **Exports.** Requirements originally included line selection and merge suggestions. Current behavior intentionally groups requests into a file while preserving each line. The server rejects grouping parameters. Admin template activation replaced the daily version selector. History is a compact download list. Source-level traceability is available in storage.
- **Operations.** The source and portable entry points have different default ports and startup behavior. Backup checks succeeded on Linux. No remote company network, live employee records or official templates were used.

## Changes made

| Problem | Safe correction | Verification |
|---|---|---|
| Browser smoke test assumed a one-second server startup | Replace fixed sleep with bounded loopback readiness checks and early exit reporting | Browser run passed again |
| Windows initialization message omitted a complete demo command and template setup | Show explicit executable paths for each alternative | Checked against management commands. BAT execution pending |
| Legacy README and guides implied old merge features or incorrect build directory | Replace outdated claims with English documentation and keep source guide entry points | Cross-reference actual screens, models and output |
| Missing project status and visual evidence | Add a dated review, matrix, annotated copies, readbacks and diagrams | [Test report](TEST_REPORT.md) |

No request logic, data schema, launcher code, access rules, runtime dependencies or binary package were changed.

## Acceptance decision

[Feature-by-feature assessment](FEATURE_STATUS.md) records the five requested classifications. [Known issues](KNOWN_ISSUES.md) gives reproducible observations and mitigations. Production acceptance depends on the [remaining checklist](../source/docs/RELEASE_CHECKLIST.md). Revisit the findings after Windows recovery, template approval and IT hosting decisions. [Project status](../PROJECT_STATUS.md)
