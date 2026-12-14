# V1.0 implementation plan

This is a record of the original work sequence. See the [feature matrix](../docs/FEATURE_STATUS.md) for delivered behavior.

1. Inventory Linux x64, Python 3.12, Git, storage and package access.
2. Build the Django application, custom user, schema and empty database migrations.
3. Establish login, roles, dashboards and language selection.
4. Implement catalogs, lookup and protected images.
5. Add multi-line requests, snapshots and revision checks.
6. Manage employees and request state changes.
7. Prepare demo templates, preview and history. The original line-selection and manual-merge plan was superseded by whole-request selection.
8. Test access, races, uploads and transaction failures.
9. Prepare Windows x64 packaging, offline dependencies, Waitress and recovery instructions.
10. Complete [external acceptance](docs/RELEASE_CHECKLIST.md) before authorizing a release tag.
