"""Idempotent synthetic database seeder for TaxLedger."""
from __future__ import annotations

import csv
from pathlib import Path

from sqlalchemy.orm import Session

from app.core.config import ROOT_DIR
from app.core.security import hash_password
from app.models import AuditLog, Client, ComplianceTask, Firm, ITRReturn, TaxRuleVersion, User
from tax_rules import list_tax_years

SYNTH_DIR = ROOT_DIR / "data" / "synthetic"

DEMO_ACCOUNTS = [
    ("admin@taxledger.demo", "Demo1234!", "Vikram Malhotra (Firm Admin)", "firm_admin", "FIRM-001"),
    ("ca@taxledger.demo", "Demo1234!", "CA Meera Iyer", "ca", "FIRM-001"),
    ("associate@taxledger.demo", "Demo1234!", "Rohan Kulkarni (Associate)", "tax_associate", "FIRM-001"),
    ("reviewer@taxledger.demo", "Demo1234!", "Priya Sharma (Reviewer)", "reviewer", "FIRM-001"),
    ("taxpayer@taxledger.demo", "Demo1234!", "Aarav Verma (Taxpayer)", "taxpayer", "FIRM-001"),
    ("guest@taxledger.demo", "Demo1234!", "Guest Explorer", "guest", "FIRM-001"),
    ("ca2@taxledger.demo", "Demo1234!", "CA Siddharth Nair (Firm 2)", "ca", "FIRM-002"),
]


def seed_database(db: Session) -> None:
    if db.query(Firm).first() is not None:
        return

    # 1. Seed Firms (first 10 from synthetic CSV for fast cold starts, full 1000+ CSV available for download)
    firms_csv = SYNTH_DIR / "ca_firms.csv"
    if firms_csv.exists():
        with firms_csv.open("r", encoding="utf-8") as f:
            for row in list(csv.DictReader(f))[:10]:
                db.add(Firm(
                    id=row["firm_id"], name=row["name"], city=row["city"],
                    state=row["state"], email=row["email"], team_size=int(row["team_size"]),
                ))
    else:
        db.add(Firm(id="FIRM-001", name="Malhotra & Associates (Demo CA)", city="Mumbai", state="Maharashtra"))
        db.add(Firm(id="FIRM-002", name="Nair Tax Partners (Demo CA)", city="Bengaluru", state="Karnataka"))
    db.flush()

    # 2. Demo Users (all 6 roles + second isolated firm)
    for email, pw, name, role, fid in DEMO_ACCOUNTS:
        db.add(User(email=email, full_name=name, password_hash=hash_password(pw), role=role, firm_id=fid))

    # 3. Clients (first 80 synthetic taxpayers distributed across FIRM-001..005 so FIRM-001 has rich workspace)
    tp_csv = SYNTH_DIR / "taxpayers.csv"
    associates = ["Rohan Kulkarni", "Ananya Iyer", "Kavya Desai", "Nikhil Joshi"]
    if tp_csv.exists():
        with tp_csv.open("r", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))[:80]
            for idx, row in enumerate(rows):
                fid = "FIRM-001" if idx < 50 else ("FIRM-002" if idx < 70 else "FIRM-003")
                db.add(Client(
                    id=row["taxpayer_id"], firm_id=fid, full_name=row["full_name"],
                    pan=row["demo_pan"], age=int(row["age"]), category=row["category"],
                    residential_status=row["residential_status"], city=row["city"], state=row["state"],
                    tax_year_id=row["tax_year_id"], preferred_regime=row["preferred_regime"],
                    email=row["email"], employer=row["employer"], return_status=row["return_status"],
                    assigned_associate=associates[idx % len(associates)],
                    gross_income_est=[1275000, 1850000, 950000, 2450000, 3200000, 680000][idx % 6],
                    fee_inr=[3500, 5500, 8500, 12000, 15000][idx % 5],
                    payment_status=["Paid", "Pending", "Invoiced"][idx % 3],
                ))

    db.flush()

    # 4. ITR Returns synced with seeded clients
    clients = db.query(Client).all()
    for idx, c in enumerate(clients):
        db.add(ITRReturn(
            id=f"ITRREC-{idx+1:04d}", firm_id=c.firm_id, client_id=c.id, client_name=c.full_name,
            tax_year_id=c.tax_year_id, form_type=["ITR-1", "ITR-2", "ITR-3", "ITR-4"][idx % 4],
            regime=c.preferred_regime, status=c.return_status,
            completion_pct=30 + (idx * 7) % 71, fee_inr=c.fee_inr,
            evidence_ref="ACK-DEMO-0001" if c.return_status in ("Filed Externally", "Verification Confirmed") else "",
        ))

    # 5. Compliance tasks
    tasks_csv = SYNTH_DIR / "compliance_tasks.csv"
    if tasks_csv.exists():
        with tasks_csv.open("r", encoding="utf-8") as f:
            for idx, row in enumerate(list(csv.DictReader(f))[:30]):
                db.add(ComplianceTask(
                    id=row["task_id"], firm_id="FIRM-001" if idx < 22 else "FIRM-002",
                    title=row["title"], due_date=row["due_date"], priority=row["priority"], status=row["status"],
                ))

    # 6. Tax rule lifecycle versions
    for y in list_tax_years():
        db.add(TaxRuleVersion(
            id=f"RULE-{y['id']}-v1", tax_year_id=y["id"], legislation=y["legislation"],
            version=y["legislation_version"], lifecycle_status="Published",
            source_url=y["source_url"], verified_date=y["verification_date"],
            notes=y["itr_schema_note"],
        ))

    db.add(AuditLog(firm_id="FIRM-001", actor_email="system@taxledger.demo", action="SEED_DEMO_DATA", target="FIRM-001..003"))
    db.commit()