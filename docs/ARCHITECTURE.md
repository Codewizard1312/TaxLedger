# TaxLedger Architecture

TaxLedger is organized as a modular monorepo that strictly separates authoritative `Decimal` tax calculations, versioned legislation rules, document extraction, REST APIs, and presentation.

## Layers

1. **`packages/tax-rules/`** — Versioned JSON rule registry (`FY2023-24`, `FY2024-25`, `FY2025-26`, `TY2026-27`), official source URLs, Cost Inflation Index (2001–02 through 2026–27), statutory deadlines, and the `1961 Act ↔ 2025 Act` section crosswalk.
2. **`packages/tax-engine/`** — Deterministic pure-Python `Decimal` computation engine (zero floating-point arithmetic). Handles progressive slabs, HRA, house property, presumptive 44AD/44ADA/44AE (Sec 58), transaction-level capital gains with CII grandfathering, VDA 30%, loss set-off, Chapter VI-A / VIII deductions with duplicate-claim prevention, Sec 87A / 156 rebate, rebate marginal relief, surcharge + surcharge marginal relief, 4% cess, interest 234A/B/C/F (Sec 423–428), and statutory rounding (Sec 288A/288B / Sec 516).
3. **`packages/itr-schema/`** — Eligibility engine for ITR-1, ITR-2, ITR-3, ITR-4 with extensible roadmap flags for ITR-5, ITR-6, and ITR-7.
4. **`packages/document-parser/`** — Document classifier and structured field extractor (PyMuPDF, PDFPlumber, Pandas) with mandatory human-review gating.
5. **`packages/validation/`** — PAN/TAN regex checks, upload type/size guards (max 10 MB), filename sanitization, and field masking (`mask_pan`, `mask_email`, `mask_phone`).
6. **`packages/analytics/`** — Break-even deduction binary-search curve simulator and local retrieval-augmented Q&A citing official sources.
7. **`apps/api/`** — FastAPI REST service with OpenAPI docs (`/docs`), SQLAlchemy 2 ORM (SQLite local / PostgreSQL prod via `DATABASE_URL`), bcrypt + JWT authentication, RBAC, and strict firm-level tenant isolation (`firm_id`).
8. **`apps/web/`** — Next.js 15 App Router frontend with TypeScript, Tailwind CSS v4, Recharts, Framer Motion, Lucide icons, light/dark modes, Command Palette (`Ctrl+K`), and 26 interactive screens.