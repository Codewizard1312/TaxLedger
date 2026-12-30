"""Reproducible synthetic dataset generator for TaxLedger (DEMO ONLY)."""
from __future__ import annotations

import csv
import json
import random
from datetime import date, timedelta
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "synthetic"
DOCS = OUT / "documents"
OUT.mkdir(parents=True, exist_ok=True)
DOCS.mkdir(parents=True, exist_ok=True)

RNG = random.Random(20261230)

FIRST = ["Aarav", "Priya", "Rohan", "Ananya", "Vikram", "Sneha", "Karthik", "Meera", "Arjun", "Divya", "Siddharth", "Neha", "Rahul", "Kavya", "Aditya", "Pooja", "Manish", "Ritu", "Nikhil", "Swati"]
LAST = ["Sharma", "Verma", "Patel", "Iyer", "Reddy", "Nair", "Mehta", "Gupta", "Joshi", "Kulkarni", "Rao", "Malhotra", "Desai", "Bansal", "Chopra", "Kapoor"]
CITIES = ["Mumbai", "Bengaluru", "Delhi", "Hyderabad", "Pune", "Chennai", "Kolkata", "Ahmedabad", "Jaipur", "Kochi"]
STATES = ["Maharashtra", "Karnataka", "Delhi", "Telangana", "Maharashtra", "Tamil Nadu", "West Bengal", "Gujarat", "Rajasthan", "Kerala"]
EMPLOYERS = ["Apex InfoSystems Pvt Ltd", "Bharat FinCore Ltd", "Surya Tech Solutions", "Indus MedHealth Corp", "Vayu Logistics India", "Deccan Cloud Labs", "Narmada Infra Ltd", "Kaveri Retail Pvt Ltd"]
STATUSES = [
    "New Client", "Documents Pending", "Documents Received", "Data Extracted",
    "Computation Complete", "Under Review", "Client Approval", "Ready for Filing",
    "Filed Externally", "Verification Confirmed",
]
CATS = ["individual", "individual", "individual", "senior", "super_senior"]
RES_STATUS = ["resident", "resident", "resident", "resident", "nri", "rnor"]
TAX_YEARS = ["FY2023-24", "FY2024-25", "FY2025-26", "TY2026-27"]
ASSETS = ["listed_equity", "equity_mf", "debt_mf", "unlisted_share", "real_estate", "gold", "bonds", "vda"]

def write_csv(name: str, headers: list[str], rows: list[list]):
    path = OUT / name
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(headers)
        w.writerows(rows)
    return len(rows)

def fake_pan(i: int) -> str:
    # Clearly fictional demo PAN format
    c1 = chr(65 + (i // 676) % 26)
    c2 = chr(65 + (i // 26) % 26)
    return f"DM{c1}{c2}P{1000 + (i % 9000):04d}{chr(65 + i % 26)}"

def main():
    counts = {}

    # 1. 100 CA Firms
    firms = []
    for i in range(1, 101):
        ci = i % len(CITIES)
        firms.append([f"FIRM-{i:03d}", f"{LAST[i % len(LAST)]} & Associates (Demo CA)", CITIES[ci], STATES[ci], f"demo-firm-{i}@taxledger.example", RNG.randint(4, 35)])
    counts["ca_firms"] = write_csv("ca_firms.csv", ["firm_id", "name", "city", "state", "email", "team_size"], firms)

    # 2. 1,000 Taxpayer Profiles (include explicit edge cases for first 12 rows)
    edge_salaries = [0, 400000, 700000, 775000, 1200000, 1275000, 1285000, 2400000, 5005000, 10010000, 20020000, 50050000]
    taxpayers = []
    for i in range(1, 1001):
        fn, ln = RNG.choice(FIRST), RNG.choice(LAST)
        ci = i % len(CITIES)
        firm_id = f"FIRM-{((i - 1) % 100) + 1:03d}"
        cat = RNG.choice(CATS)
        age = RNG.randint(80, 88) if cat == "super_senior" else (RNG.randint(60, 79) if cat == "senior" else RNG.randint(23, 58))
        res = RNG.choice(RES_STATUS) if i > 12 else "resident"
        ty = "TY2026-27" if i <= 400 else RNG.choice(TAX_YEARS)
        reg = RNG.choice(["new", "old"])
        taxpayers.append([
            f"TP-{i:04d}", firm_id, f"{fn} {ln}", fake_pan(i), age, cat, res,
            CITIES[ci], STATES[ci], ty, reg, f"user{i}@demo.taxledger.example",
            RNG.choice(EMPLOYERS), RNG.choice(STATUSES),
        ])
    counts["taxpayers"] = write_csv(
        "taxpayers.csv",
        ["taxpayer_id", "firm_id", "full_name", "demo_pan", "age", "category", "residential_status", "city", "state", "tax_year_id", "preferred_regime", "email", "employer", "return_status"],
        taxpayers,
    )

    # 3. 5,000 Salary Records
    salaries = []
    for i in range(1, 5001):
        tp_idx = ((i - 1) % 1000) + 1
        gross = edge_salaries[tp_idx - 1] if i <= 12 else RNG.choice([450000, 680000, 950000, 1275000, 1650000, 2200000, 3100000, 4800000, 6200000])
        basic = int(gross * 0.45)
        hra = int(gross * 0.20)
        bonus = int(gross * 0.10)
        tds = int(max(0, (gross - 1275000) * 0.18))
        salaries.append([f"SAL-{i:05d}", f"TP-{tp_idx:04d}", RNG.choice(EMPLOYERS), RNG.choice(TAX_YEARS), gross, basic, hra, bonus, tds])
    counts["salary_records"] = write_csv("salary_records.csv", ["record_id", "taxpayer_id", "employer", "tax_year_id", "gross_salary", "basic", "hra", "bonus", "tds_deducted"], salaries)

    # 4. 10,000 Capital Gains Transactions
    cgs = []
    base_d = date(2021, 1, 1)
    for i in range(1, 10001):
        tp_idx = ((i - 1) % 1000) + 1
        at = RNG.choice(ASSETS)
        acq = base_d + timedelta(days=RNG.randint(0, 1400))
        disp = acq + timedelta(days=RNG.randint(30, 900))
        if disp > date(2026, 12, 20):
            disp = date(2026, 12, 20)
        cost = RNG.randint(25000, 600000) if at != "real_estate" else RNG.randint(2500000, 8500000)
        mult = RNG.uniform(0.82, 1.65)
        sale = int(cost * mult)
        cgs.append([f"CG-{i:05d}", f"TP-{tp_idx:04d}", at, acq.isoformat(), disp.isoformat(), cost, sale, RNG.randint(0, 2500)])
    counts["capital_gains_txns"] = write_csv("capital_gains_txns.csv", ["txn_id", "taxpayer_id", "asset_type", "acquisition_date", "disposal_date", "acquisition_cost", "sale_consideration", "transfer_expenses"], cgs)

    # 5. 5,000 Bank Interest Records
    interests = []
    banks = ["State Demo Bank", "Bharat Urban Bank", "Indus Savings Bank", "Kaveri Finance Bank"]
    for i in range(1, 5001):
        tp_idx = ((i - 1) % 1000) + 1
        sav = RNG.randint(2000, 48000)
        fd = RNG.randint(0, 180000)
        interests.append([f"INT-{i:05d}", f"TP-{tp_idx:04d}", RNG.choice(banks), RNG.choice(TAX_YEARS), sav, fd, int(fd * 0.10 if fd > 40000 else 0)])
    counts["bank_interest_records"] = write_csv("bank_interest_records.csv", ["record_id", "taxpayer_id", "bank_name", "tax_year_id", "savings_interest", "fd_interest", "tds_deducted"], interests)

    # 6. 10,000 TDS & TCS Records
    tds_rows = []
    secs = ["192", "194A", "194C", "194J", "194H", "206C(1H)"]
    for i in range(1, 10001):
        tp_idx = ((i - 1) % 1000) + 1
        sec = RNG.choice(secs)
        paid = RNG.randint(15000, 650000)
        rate = 0.10 if sec in ("194A", "194J") else (0.02 if sec == "194C" else 0.05)
        tds_rows.append([f"TDS-{i:05d}", f"TP-{tp_idx:04d}", f"DMTA{10000 + (i % 89999):05d}A", sec, f"Q{(i % 4) + 1}", paid, int(paid * rate), "Matched" if i % 11 else "Mismatch"])
    counts["tds_tcs_records"] = write_csv("tds_tcs_records.csv", ["record_id", "taxpayer_id", "demo_tan", "section", "quarter", "amount_paid", "tax_deducted", "status"], tds_rows)

    # 7. 2,000 Deduction Records
    deds = []
    for i in range(1, 2001):
        tp_idx = ((i - 1) % 1000) + 1
        deds.append([
            f"DED-{i:05d}", f"TP-{tp_idx:04d}", RNG.choice(TAX_YEARS),
            RNG.randint(0, 150000), RNG.randint(0, 50000), RNG.randint(0, 50000),
            RNG.randint(0, 50000), RNG.randint(0, 60000), RNG.randint(0, 25000),
        ])
    counts["deduction_records"] = write_csv("deduction_records.csv", ["record_id", "taxpayer_id", "tax_year_id", "sec_80c", "sec_80ccd_1b", "sec_80d", "sec_80e", "sec_80g", "sec_80tta_ttb"], deds)

    # 8. 1,000 ITR Preparation Records
    itrs = []
    for i in range(1, 1001):
        itrs.append([f"ITRREC-{i:04d}", f"TP-{i:04d}", taxpayers[i - 1][9], RNG.choice(["ITR-1", "ITR-2", "ITR-3", "ITR-4"]), taxpayers[i - 1][10], taxpayers[i - 1][13], RNG.randint(45, 100), RNG.randint(2500, 18000)])
    counts["itr_records"] = write_csv("itr_records.csv", ["itr_id", "taxpayer_id", "tax_year_id", "form_type", "regime", "status", "completion_pct", "fee_inr"], itrs)

    # 9. 500 Compliance Tasks
    tasks = []
    for i in range(1, 501):
        due = date(2026, 6, 15) + timedelta(days=RNG.randint(0, 300))
        tasks.append([f"TASK-{i:04d}", f"FIRM-{((i - 1) % 100) + 1:03d}", RNG.choice(["Advance Tax Follow-up", "Form 16 Verification", "AIS Discrepancy Review", "Tax Audit Checklist", "Client Approval Pending"]), due.isoformat(), RNG.choice(["High", "Medium", "Low"]), RNG.choice(["Open", "In Progress", "Completed"])])
    counts["compliance_tasks"] = write_csv("compliance_tasks.csv", ["task_id", "firm_id", "title", "due_date", "priority", "status"], tasks)

    # 10. 50 Synthetic Watermarked Financial Documents (35 PDFs + 15 CSVs)
    for i in range(1, 36):
        tp = taxpayers[i - 1]
        pdf_path = DOCS / f"demo_form16_{i:02d}_{tp[0]}.pdf"
        c = canvas.Canvas(str(pdf_path), pagesize=A4)
        c.saveState()
        c.setFont("Helvetica-Bold", 38)
        c.setFillColorRGB(0.90, 0.90, 0.92)
        c.translate(300, 420)
        c.rotate(45)
        c.drawCentredString(0, 0, "DEMO - NOT FOR OFFICIAL USE")
        c.restoreState()

        gross = edge_salaries[i - 1] if i <= 12 else RNG.randint(650000, 3200000)
        tds = int(max(0, (gross - 1275000) * 0.16))
        c.setFont("Helvetica-Bold", 16)
        c.setFillColorRGB(0.06, 0.09, 0.16)
        c.drawString(50, 790, "FORM NO. 16 (SYNTHETIC DEMO SAMPLE)")
        c.setFont("Helvetica", 10)
        c.drawString(50, 772, "DEMO - NOT FOR OFFICIAL USE | Generated by TaxLedger")
        y = 735
        lines = [
            f"Employee Name: {tp[2]}",
            f"PAN: {tp[3]}",
            f"Employer: {tp[12]}",
            f"TAN: DMTA{10000 + i:05d}A",
            f"Tax Year / AY: {tp[9]}",
            f"Gross Salary: {gross}",
            f"Standard Deduction: 75000",
            f"Total Tax Deducted: {tds}",
            f"Savings Account Interest: {RNG.randint(4000, 28000)}",
            f"80C Investment: {RNG.randint(50000, 150000)}",
            f"80D Health Insurance: {RNG.randint(12000, 45000)}",
        ]
        for line in lines:
            c.drawString(50, y, line)
            y -= 24
        c.save()

    for i in range(36, 51):
        csv_path = DOCS / f"demo_broker_cg_{i:02d}.csv"
        with csv_path.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["asset_type", "description", "acquisition_date", "disposal_date", "acquisition_cost", "sale_consideration", "transfer_expenses", "stt_paid"])
            for j in range(6):
                at = RNG.choice(["listed_equity", "equity_mf", "gold", "vda"])
                cost = RNG.randint(40000, 250000)
                w.writerow([at, f"DEMO-SEC-{i}-{j}", "2024-02-10", "2026-08-18", cost, int(cost * RNG.uniform(0.9, 1.5)), 250, "true"])

    counts["synthetic_documents"] = 50
    manifest = {"generated_at": "2026-12-30", "seed": 20261230, "watermark": "DEMO - NOT FOR OFFICIAL USE", "counts": counts}
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))

if __name__ == "__main__":
    main()