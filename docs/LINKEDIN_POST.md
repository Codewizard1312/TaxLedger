# TaxLedger — LinkedIn Post & Portfolio Description

## Short Announcement

I just built **TaxLedger** — an independent, enterprise-grade Indian Taxation, ITR Preparation & CA Practice Management Platform supporting both the **Income Tax Act, 1961** and the **Income-tax Act, 2025 (TY 2026–27)**.

What's inside:
- Pure-Python `Decimal` tax computation engine (98% test coverage, zero floating-point math) covering FY 2023–24 through TY 2026–27
- Progressive slabs, ₹75k standard deduction, ₹60k Sec 87A / 156 rebate, marginal relief, surcharge caps (15% CG / 25% New / 37% Old), & Sec 516 statutory rounding
- 26 interactive Next.js 15 screens: Executive Overview, Calculators, Regime Comparison, Capital Gains, Presumptive 44AD/44ADA (Sec 58), Document Intelligence (PyMuPDF + human review), AIS/26AS Reconciliation, 16-Step ITR Workspace, CA Client Directory, Compliance Calendar (.ics), & Rule Admin
- Multi-tenant JWT RBAC backend (FastAPI + SQLAlchemy) with strict firm-level isolation and ReportLab/OpenPyXL exports
- Reproducible synthetic dataset (1,000 taxpayers, 100 CA firms, 10,000 CG trades, 10,000 TDS rows, 50 watermarked demo PDFs/CSVs)

Note: Educational portfolio project using synthetic data only — not affiliated with the Income Tax Department.

Repo: https://github.com/Codewizard1312/TaxLedger

#FinTech #FullStack #NextJS #FastAPI #Python #IndianTaxation #SoftwareEngineering