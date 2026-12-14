# Design decisions

The Django monolith uses immediate SQLite transactions, Employee ID as username and local business dates in Asia/Ho_Chi_Minh. Material numbers are case-sensitive text. Quantities have up to three fractional digits. RFQ dates remain optional. No unit conversion or cancellation workflow is defined.

WhiteNoise serves static assets. Django views protect private files. Product snapshots retain their image paths. Administrative routes use application roles. The final export design preserves individual lines.

See [architecture](../../docs/ARCHITECTURE.md) for transaction boundaries and [open decisions](../../docs/KNOWN_ISSUES.md) for transport, retention and template constraints.
