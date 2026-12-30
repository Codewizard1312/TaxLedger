"""PDF, Excel, CSV, and preparation worksheet export endpoints."""
from __future__ import annotations

import io
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from openpyxl import Workbook
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from app.core.config import ROOT_DIR
from tax_engine import TaxCalculationInput, compare_regimes

router = APIRouter(prefix="/api/reports", tags=["Financial Reports & Exports"])

ALLOWED_CSVS = {
    "taxpayers", "ca_firms", "salary_records", "capital_gains_txns",
    "bank_interest_records", "tds_tcs_records", "deduction_records",
    "itr_records", "compliance_tasks",
}


@router.post("/computation-pdf")
def export_computation_pdf(inp: TaxCalculationInput):
    comp = compare_regimes(inp)
    chosen = comp.new_regime if comp.recommended_regime == "new" else comp.old_regime
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    # Diagonal watermark
    c.saveState()
    c.setFont("Helvetica-Bold", 34)
    c.setFillColorRGB(0.92, 0.93, 0.95)
    c.translate(300, 420)
    c.rotate(42)
    c.drawCentredString(0, 0, "DEMO - NOT FOR OFFICIAL USE")
    c.restoreState()

    c.setFillColor(colors.HexColor("#0F172A"))
    c.setFont("Helvetica-Bold", 18)
    c.drawString(48, 792, "TaxLedger — Tax Computation Report")
    c.setFont("Helvetica", 9.5)
    c.setFillColor(colors.HexColor("#475569"))
    c.drawString(48, 774, f"{comp.tax_year_label} | {comp.legislation} | Generated {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}")
    c.drawString(48, 760, "INDEPENDENT EDUCATIONAL PORTFOLIO WORKSHEET — NOT GOVERNMENT FILING READY")

    y = 724
    rows = [
        ("Recommended Regime", f"{comp.recommended_regime.upper()} ({chosen.regime_section})"),
        ("Gross Total Income", f"INR {int(chosen.gross_total_income):,}"),
        ("Deductions Allowed (Recommended)", f"INR {int(chosen.deductions_allowed):,}"),
        ("Net Taxable Income (Rounded to 10)", f"INR {int(chosen.net_taxable_income_rounded):,}"),
        ("New Regime Total Tax", f"INR {int(comp.new_regime.total_tax_liability):,}"),
        ("Old Regime Total Tax", f"INR {int(comp.old_regime.total_tax_liability):,}"),
        ("Potential Savings", f"INR {int(comp.savings_amount):,}"),
        ("Break-Even Extra Deduction", f"INR {int(comp.breakeven_deduction_estimate):,}"),
        ("Health & Education Cess (4%)", f"INR {int(chosen.cess_amount):,}"),
        ("Credits (TDS/TCS/Advance Tax)", f"INR {int(chosen.total_credits):,}"),
        ("Net Tax Payable / (Refund)", f"INR {int(chosen.net_tax_payable):,} / ({int(chosen.estimated_refund):,})"),
    ]
    c.setFont("Helvetica-Bold", 11)
    c.setFillColor(colors.HexColor("#059669"))
    c.drawString(48, y, "Executive Summary")
    y -= 20
    c.setFont("Helvetica", 10)
    c.setFillColor(colors.HexColor("#0F172A"))
    for k, v in rows:
        c.drawString(48, y, k)
        c.drawRightString(545, y, v)
        y -= 18

    y -= 16
    c.setFont("Helvetica-Bold", 11)
    c.setFillColor(colors.HexColor("#0F172A"))
    c.drawString(48, y, "Calculation Trace (Recommended Regime)")
    y -= 18
    c.setFont("Helvetica", 9)
    for t in chosen.trace[:14]:
        c.drawString(48, y, f"{t.step}. [{t.stage}] {t.description[:52]} ({t.section_ref})")
        c.drawRightString(545, y, f"INR {int(t.amount):,}")
        y -= 15
        if y < 90:
            break

    c.setFont("Helvetica", 8)
    c.setFillColor(colors.HexColor("#64748B"))
    c.drawString(48, 48, f"Official Reference: {chosen.source_url} | Verified: {chosen.verification_date}")
    c.save()
    buf.seek(0)
    return StreamingResponse(
        buf, media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=taxledger-{inp.tax_year_id}-computation.pdf"},
    )


@router.post("/computation-xlsx")
def export_computation_xlsx(inp: TaxCalculationInput):
    comp = compare_regimes(inp)
    wb = Workbook()
    ws = wb.active
    ws.title = "Regime Comparison"
    ws.append(["TaxLedger Computation Worksheet (DEMO - NOT FOR OFFICIAL USE)"])
    ws.append(["Tax Year", comp.tax_year_label, "Legislation", comp.legislation])
    ws.append([])
    ws.append(["Metric", "New Regime", "Old Regime"])
    for label, field in [
        ("Gross Total Income", "gross_total_income"),
        ("Standard Deduction", "standard_deduction"),
        ("Deductions Allowed", "deductions_allowed"),
        ("Net Taxable Income (Rounded)", "net_taxable_income_rounded"),
        ("Normal Slab Tax", "normal_slab_tax"),
        ("Special-Rate Tax", "special_rate_tax"),
        ("Rebate (87A / 156)", "rebate_amount"),
        ("Marginal Relief (Rebate)", "marginal_relief_rebate"),
        ("Surcharge", "surcharge_final"),
        ("Health & Education Cess", "cess_amount"),
        ("Total Tax Liability", "total_tax_liability"),
        ("Estimated Refund", "estimated_refund"),
        ("Net Tax Payable", "net_tax_payable"),
    ]:
        ws.append([label, int(getattr(comp.new_regime, field)), int(getattr(comp.old_regime, field))])

    ws2 = wb.create_sheet("Calculation Trace")
    ws2.append(["Step", "Stage", "Description", "Section", "Amount (INR)", "Note"])
    for t in comp.new_regime.trace:
        ws2.append([t.step, t.stage, t.description, t.section_ref, int(t.amount), t.note])

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename=taxledger-{inp.tax_year_id}-worksheet.xlsx"},
    )


@router.get("/dataset-csv/{name}")
def download_dataset_csv(name: str):
    if name not in ALLOWED_CSVS:
        raise HTTPException(status_code=404, detail="Unknown dataset.")
    path = ROOT_DIR / "data" / "synthetic" / f"{name}.csv"
    if not path.exists():
        raise HTTPException(status_code=404, detail="Synthetic dataset file not found.")
    return FileResponse(path, media_type="text/csv", filename=f"taxledger-demo-{name}.csv")