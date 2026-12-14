# Database design

[Application models](../source/rms/models.py) · [Migrations](../source/rms/migrations/) · [Credential storage](../source/rms/account_store.py)

## Domain relationships

The diagram covers concrete RMS models. Framework session and permission tables are omitted. Product, Device, Master and Stamp are abstract mixins.

```mermaid
erDiagram
  User ||--o{ Request : owns
  User ||--o{ Equipment : creates
  User ||--o{ Equipment : edits
  User ||--o{ Material : creates
  User ||--o{ Material : edits
  Request ||--o{ Item : contains
  Equipment o|--o{ Item : supplies
  Material o|--o{ Item : supplies
  ExcelTemplate ||--o{ ExportBatch : formats
  User ||--o{ ExportBatch : publishes
  ExportBatch ||--o{ ExportRow : records
  ExportRow ||--o{ ExportRowSource : traces
  Item ||--o| ExportRowSource : contributes
  User ||--o{ AuditLog : acts
```

| Record | Key data and constraints |
|---|---|
| User | Unique username as Employee ID, full name, department, team, role, active and temporary flags |
| Equipment | Name, model, brand, category, specification, unit, image, creator, editor and active flag. Identity matching is application logic. |
| Material | Unique number up to 80 characters, name, model, specification, optional image, creator, editor and active flag |
| Request | Unique UUID token, owner, kind, status, version and timestamps. Display code combines kind with the shared numeric key. |
| Item | Copied product fields, optional origin, purpose, remarks and RFQ date. Quantity is decimal(12,3), nullable for drafts, positive if present. At most one master reference. |
| ExcelTemplate | Unique kind and version pair, file path and JSON mapping with digest |
| ExportBatch | Template, Admin, creation time, unique file path, count and status |
| ExportRow | Batch, position and decimal(18,3) quantity |
| ExportRowSource | Protected row reference and unique one-to-one item link |
| AuditLog | Actor, timestamp, action, text target and optional before/after JSON. Target is not a foreign key. |

## Follow an exported item

Start with the batch path, enumerate rows by position, follow each source to Item and then Request and owner. Current generation creates one source per row. A request reports exported when it has lines and all have sources. Editing is stricter and stops at the first source. Item rows cascade on request deletion, but the UI permits only owner draft deletion. Referenced masters and export sources use protected relationships.

A request snapshot is a copy of field values and a file reference. Editing a master does not refresh old item descriptions. Editable revisions can replace item IDs. Audit snapshots preserve prior values for review. Deleting an image directly from storage can still break a reference.

## Recovery unit

`data/rms.sqlite3` holds application records and a password marker derived from the encoded hash. `data/admin_account.sqlite3` and `data/user_account.sqlite3` each contain an attached `accounts` table keyed by user ID, with unique employee ID, full name, password hash and active flag. Role changes move credentials between stores. They are not Django models. Missing migrated account files prevent normal startup.

Restore all three files, the secret, media, template versions and exported workbooks together. The [backup tool](../source/scripts/storage.py) checks each database and file digests. Verify cross-file references and actual sign-in after recovery. [Recovery steps](DEPLOYMENT_GUIDE.md#backup-and-restore)
