![TaxLedger Banner](assets/github-banner.png)

# TaxLedger

**Enterprise Indian Taxation, ITR Preparation & CA Practice Management Platform**

> Independent educational and professional portfolio project using **synthetic demo data only**. Not affiliated with, endorsed by, or authorized by the Government of India, CBDT, or the Income Tax Department.

[![CI](https://github.com/Codewizard1312/TaxLedger/actions/workflows/ci.yml/badge.svg)](https://github.com/Codewizard1312/TaxLedger/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-emerald.svg)](LICENSE)

## Live Deployment (Free Tier)

- **Web Application**: https://taxledger.vercel.app
- **Backend API**: https://taxledger-api.vercel.app
- **OpenAPI Docs**: https://taxledger-api.vercel.app/docs
- **GitHub Repository**: https://github.com/Codewizard1312/TaxLedger

## Overview

TaxLedger delivers an end-to-end Chartered Accountant workflow supporting both the **Income Tax Act, 1961** (`FY 2023–24`, `FY 2024–25`, `FY 2025–26`) and the **Income-tax Act, 2025** (`TY 2026–27`, effective 1 April 2026). All authoritative tax calculations are performed by a deterministic pure-Python **`Decimal` computation engine** (zero floating-point arithmetic, **98% automated test coverage**).

## Key Features

- **26 Interactive Next.js 15 Modules** — Executive Overview, Basic & Advanced Calculators, Old vs New Regime Comparison, Taxpayer Profile, Salary (multiple employers + HRA), House Property, Business/Profession (`44AD`/`44ADA`/`44AE` / `Sec 58`), Capital Gains Engine (date-dependent holding periods, CII grandfathering, VDA 30%), Other Sources, Deductions (`1961 ↔ 2025` mapped + duplicate-claim guard), TDS/TCS Reconciliation, Advance Tax (`234B/C`), AIS & Form 26AS Reconciliation, Document Intelligence (PyMuPDF + mandatory human review), ITR Eligibility Wizard (`ITR-1/2/3/4`), 16-Step ITR Workspace, 10-Stage Return Tracker (evidence-gated), Tax Planning Simulator, Compliance Calendar (`.ics`), CA Firm Analytics, Reports & Exports (PDF/XLSX/CSV/JSON), Rule Admin, Local RAG Knowledge Assistant, Client Management, and JWT Role Switcher.
- **Versioned Tax Legislation Engine** — Progressive TY 2026–27 slabs (`0–4–8–12–16–20–24L`), ₹75,000 new / ₹50,000 old standard deduction, ₹60,000 Sec 87A / 156 rebate up to ₹12L normal income, rebate marginal relief, special-rate exclusions, surcharge & surcharge marginal relief (15% CG cap / 25% New cap / 37% Old), 4% cess, interest `234A/B/C/F` (`Sec 423–428`), and statutory rounding (`Sec 288A/288B` / `Sec 516`).
- **Multi-Tenant Security & RBAC** — `bcrypt` + JWT authentication, 6 roles (`guest`, `taxpayer`, `tax_associate`, `reviewer`, `ca`, `firm_admin`), strict `firm_id` tenant isolation, masked PANs/emails, upload validation, security headers, and audit trail logging.
- **Document Intelligence & Local RAG** — Real PDF/CSV/Excel extraction via PyMuPDF, PDFPlumber & Pandas with classification confidence, page references, and mandatory human-review confirmation before use.
- **Reproducible Synthetic Dataset** (`seed=20261230`) — 1,000 taxpayers, 100 CA firms, 5,000 salary records, 10,000 capital gains trades, 5,000 bank interest rows, 10,000 TDS/TCS rows, 2,000 deduction rows, 1,000 ITR records, 500 compliance tasks, and 50 watermarked demo documents (35 PDFs + 15 CSVs).

## Architecture

![Architecture Diagram](assets/architecture-diagram.svg)

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [docs/SECURITY.md](docs/SECURITY.md), and [docs/OFFICIAL_SOURCES.md](docs/OFFICIAL_SOURCES.md).

## Monorepo Structure

```text
TaxLedger/
  apps/
    web/                # Next.js 15, TypeScript, Tailwind CSS v4, Recharts
    api/                # FastAPI, SQLAlchemy 2, JWT RBAC, ReportLab, OpenPyXL
  packages/
    tax-engine/         # Deterministic Decimal tax engine (98% test coverage)
    tax-rules/          # Versioned FY23-24..TY26-27 rules, CII & crosswalk
    itr-schema/         # ITR-1..4 eligibility engine (ITR-5..7 planned)
    document-parser/    # PyMuPDF / PDFPlumber / Pandas classifier & extractor
    validation/         # PAN/TAN, masking & upload security guards
    analytics/          # Break-even curve & official-source RAG assistant
  data/
    official-rules/     # Verified JSON rule registry
    synthetic/          # Reproducible demo CSVs & 50 watermarked docs
  tests/                # Unit, integration, regression & security tests
  docs/                 # Architecture, Security, Sources & LinkedIn copy
  assets/               # Banner, LinkedIn thumbnail (1200x627) & SVG diagram
  .github/workflows/    # GitHub Actions CI
```

## Quick Start (Local)

```bash
# 1. Backend
uv venv .venv --python 3.14
uv pip install --python .venv/Scripts/python.exe -r apps/api/requirements.txt pytest pytest-cov httpx
set PYTHONPATH=apps/api;packages/tax-rules;packages/tax-engine;packages/itr-schema;packages/document-parser;packages/validation;packages/analytics
.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000

# 2. Frontend
cd apps/web
npm install
npm run dev
```

Or run with Docker:
```bash
docker compose up --build
```

## Demo Credentials (Synthetic Only)

| Role | Email | Password | Firm |
| :--- | :--- | :--- | :--- |
| Firm Admin | `admin@taxledger.demo` | `Demo1234!` | `FIRM-001` |
| Chartered Accountant | `ca@taxledger.demo` | `Demo1234!` | `FIRM-001` |
| Tax Associate | `associate@taxledger.demo` | `Demo1234!` | `FIRM-001` |
| Reviewer | `reviewer@taxledger.demo` | `Demo1234!` | `FIRM-001` |
| Taxpayer | `taxpayer@taxledger.demo` | `Demo1234!` | `FIRM-001` |
| Guest | `guest@taxledger.demo` | `Demo1234!` | `FIRM-001` |
| Isolated Firm 2 CA | `ca2@taxledger.demo` | `Demo1234!` | `FIRM-002` |

## Testing Results

```text
pytest tests/ --cov=packages/tax-engine/tax_engine
28 passed (unit, regression, integration, RBAC, tenant isolation, PDF/XLSX, doc parsing)
tax-engine coverage: 98% (672 statements, 16 missed)
tsc --noEmit: 0 errors
```

## Official Tax-Law Sources (Verified 2026-12-30)

- https://www.incometax.gov.in/
- https://www.incometaxindia.gov.in/
- https://www.indiabudget.gov.in/
- https://www.indiacode.nic.in/
- https://www.gst.gov.in/

## Known Limitations & Disclaimer

- TY 2026–27 exports are labelled as **internal preparation worksheets** (not official government-filing JSON) until CBDT publishes final Income-tax Act, 2025 schemas.
- `ITR-5`, `ITR-6`, and `ITR-7` are scoped as future roadmap modules and intentionally disabled.
- Scanned image-only PDFs require Tesseract OCR installed on the host runtime.
- No government portal login, CAPTCHA bypass, OTP handling, or automated e-filing is implemented.
- **No billing or paid cloud services are used.** Free-tier deployment configuration provided for Vercel + Docker.

## License

MIT — see [LICENSE](LICENSE).