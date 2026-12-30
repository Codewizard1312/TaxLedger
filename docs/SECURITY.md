# Security & Privacy Controls

TaxLedger is designed for **synthetic-data-only public demonstration**. Never enter real PAN, Aadhaar, full bank account numbers, or sensitive client files into the public demo.

## Implemented Controls

- **Authentication**: `bcrypt` password hashing and signed JWT sessions with expiry.
- **Role-Based Access Control (RBAC)**: `guest`, `taxpayer`, `tax_associate`, `reviewer`, `ca`, and `firm_admin` roles. Rule lifecycle mutations require `firm_admin`.
- **Tenant Isolation**: Every `Client`, `ITRReturn`, `ComplianceTask`, and `DocumentRecord` query is scoped strictly by `firm_id`. Verified via automated cross-tenant isolation tests (`FIRM-002` receives `404` on `FIRM-001` records).
- **Evidence Gate**: Returns cannot transition to `Filed Externally` or `Verification Confirmed` without a supporting acknowledgement reference.
- **Sensitive Field Masking**: PAN (`DM***10**A`) and email addresses are masked in directory listings.
- **Upload Safety**: File extension allowlist (`.pdf`, `.csv`, `.xlsx`, `.xls`, `.txt`, `.json`), 10 MB cap, filename sanitization.
- **HTTP Security Headers**: `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`.
- **Zero Portal Automation**: TaxLedger never automates government portal logins, CAPTCHAs, OTPs, e-verification, or return submission.
- **Zero External AI Leakage**: The local knowledge assistant retrieves strictly from the bundled verified rule registry.