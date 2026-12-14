# Architecture and operating boundaries

[Runtime diagram](../README.md#system-architecture) · [Database](DATABASE_DESIGN.md) · [Deployment](DEPLOYMENT_GUIDE.md)

## Delivery and operation

```mermaid
flowchart TB
  subgraph Development
    C[Codex Cloud development and QA] -->|Reviewed branch| G[Private GitHub source and ZIP]
  end
  subgraph Installation
    G -->|Authorized transfer| W[Local Windows installation]
    G -->|Source and prepared wheels| H[Candidate managed host]
  end
  subgraph Operation
    L[Local browser] -->|Loopback| W
    B[Employee and Admin browsers] -. Future approved LAN .-> H
    W --> F[Local SQLite and files]
    H --> S[Host SQLite and files]
  end
```

The two installations have independent data. They do not synchronize. A file share alone cannot execute Django. A future shared installation needs a running web process, a protected data location and an approved URL. No code hosting or cloud service is on the ordinary request path.

## Request path

1. [Waitress](../source/serve.py) serves the WSGI application. WhiteNoise serves collected local static assets. Uploaded images and workbooks use controlled views.
2. [Access middleware](../source/rms/permissions.py) redirects unauthenticated sessions and restricts temporary accounts to profile changes. Django enforces CSRF checks. Views scope records to their owners or require Admin.
3. [Forms](../source/rms/forms.py) apply different checks to drafts and submissions. The [request view](../source/rms/requests.py) checks tokens, versions and editing eligibility. [Line persistence](../source/rms/services.py) replaces editable lines, resolves master references and records before and after values.
4. [Catalog routes](../source/rms/catalog.py) distinguish active lookup results from administrative maintenance. Images are normalized to JPEG under new filenames. Old references may remain necessary.
5. [Template registration](../source/rms/template_admin.py) and [export](../source/rms/exports.py) use separate signed payloads. The workbook service writes the file before publishing database records.

## Consistency boundary

```mermaid
sequenceDiagram
  participant A as Administrator
  participant D as Django
  participant Q as SQLite
  participant F as Local files
  A->>D: Select pending requests
  D->>Q: Read eligible lines and latest template
  D-->>A: Signed preview
  A->>D: Confirm within 15 minutes
  D->>Q: Recheck owner of preview, versions and eligibility
  D->>F: Validate digest and write workbook
  D->>Q: Record batch, rows, sources, states and audit
  D-->>A: Open export history
```

SQLite uses immediate transactions with a 20-second timeout. Competing writers can wait during workbook generation. Filesystem writes cannot roll back with database transactions. Check for unmatched files after failures. No worker queue, replicated store or automatic cloud synchronization is configured.

## Authentication and session boundaries

The sign-in endpoint counts POST attempts by remote address, including registration. The sixteenth attempt in the five-minute cache window returns HTTP 429. Successful password sign-in clears the counter. Local enrollment checks both the remote loopback address and the local Host name. A session identifies the account on subsequent requests. Password changes rotate the stored marker. Protected responses receive a private, no-store policy through the access middleware.

## Design constraints

The business timezone is Asia/Ho_Chi_Minh. Creation, submission and batch times drive different filters. Local assets support offline browsers when the host remains reachable. The browser still needs a connection to that host. The attached SQLite credential design requires specific migration work before adopting another database engine.
