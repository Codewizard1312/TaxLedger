"""Multi-tenant CA practice management, returns workflow, compliance, analytics, and rule admin."""
from __future__ import annotations

from collections import Counter
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user, get_optional_user, require_roles
from app.models import AuditLog, Client, ComplianceTask, ITRReturn, TaxRuleVersion
from tax_rules import get_tax_year_rule
from validation import is_valid_pan, mask_email, mask_pan

router = APIRouter(prefix="/api", tags=["CA Practice Management"])

RETURN_STAGES = [
    "New Client", "Documents Pending", "Documents Received", "Data Extracted",
    "Computation Complete", "Under Review", "Client Approval", "Ready for Filing",
    "Filed Externally", "Verification Confirmed",
]

LIFECYCLE_STAGES = ["Draft", "Verified", "Tested", "Approved", "Published", "Archived"]


def _firm_scope(user: dict | None) -> str:
    return (user or {}).get("firm_id", "FIRM-001")


def _serialize_client(c: Client) -> dict:
    return {
        "id": c.id, "firm_id": c.firm_id, "full_name": c.full_name,
        "pan_masked": mask_pan(c.pan), "email_masked": mask_email(c.email),
        "age": c.age, "category": c.category, "residential_status": c.residential_status,
        "city": c.city, "state": c.state, "tax_year_id": c.tax_year_id,
        "preferred_regime": c.preferred_regime, "employer": c.employer,
        "return_status": c.return_status, "assigned_associate": c.assigned_associate,
        "gross_income_est": c.gross_income_est, "fee_inr": c.fee_inr,
        "payment_status": c.payment_status, "notes": c.notes,
    }


@router.get("/clients")
def list_clients(
    search: str = Query(""),
    status_filter: str = Query(""),
    regime: str = Query(""),
    user=Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    fid = _firm_scope(user)
    q = db.query(Client).filter(Client.firm_id == fid)
    if search:
        like = f"%{search.strip()}%"
        q = q.filter(Client.full_name.ilike(like) | Client.city.ilike(like) | Client.id.ilike(like))
    if status_filter:
        q = q.filter(Client.return_status == status_filter)
    if regime:
        q = q.filter(Client.preferred_regime == regime)
    rows = q.order_by(Client.id).all()
    return {"firm_id": fid, "total": len(rows), "clients": [_serialize_client(r) for r in rows]}


@router.get("/clients/{client_id}")
def get_client(client_id: str, user=Depends(get_current_user), db: Session = Depends(get_db)):
    fid = user["firm_id"]
    c = db.query(Client).filter(Client.id == client_id, Client.firm_id == fid).first()
    if not c:
        raise HTTPException(status_code=404, detail="Client not found in your firm workspace.")
    return _serialize_client(c)


class CreateClientReq(BaseModel):
    full_name: str
    pan: str
    age: int = 32
    category: str = "individual"
    residential_status: str = "resident"
    city: str = "Mumbai"
    state: str = "Maharashtra"
    tax_year_id: str = "TY2026-27"
    preferred_regime: str = "new"
    email: str = ""
    employer: str = ""
    assigned_associate: str = "Rohan Kulkarni"
    gross_income_est: int = 1275000
    fee_inr: int = 5500


@router.post("/clients", status_code=201)
def create_client(req: CreateClientReq, user=Depends(get_current_user), db: Session = Depends(get_db)):
    if not is_valid_pan(req.pan):
        raise HTTPException(status_code=400, detail="Invalid PAN format (expected AAAAA9999A).")
    fid = user["firm_id"]
    count = db.query(Client).count()
    cid = f"TP-{count + 1001:04d}"
    c = Client(
        id=cid, firm_id=fid, full_name=req.full_name.strip(), pan=req.pan.upper(),
        age=req.age, category=req.category, residential_status=req.residential_status,
        city=req.city, state=req.state, tax_year_id=req.tax_year_id,
        preferred_regime=req.preferred_regime, email=req.email, employer=req.employer,
        assigned_associate=req.assigned_associate, gross_income_est=req.gross_income_est, fee_inr=req.fee_inr,
    )
    db.add(c)
    db.add(ITRReturn(
        id=f"ITRREC-{count + 1001:04d}", firm_id=fid, client_id=cid, client_name=c.full_name,
        tax_year_id=c.tax_year_id, form_type="ITR-1", regime=c.preferred_regime,
        status="New Client", completion_pct=15, fee_inr=c.fee_inr,
    ))
    db.add(AuditLog(firm_id=fid, actor_email=user["email"], action="CREATE_CLIENT", target=cid))
    db.commit()
    return _serialize_client(c)


@router.get("/returns")
def list_returns(user=Depends(get_optional_user), db: Session = Depends(get_db)):
    fid = _firm_scope(user)
    rows = db.query(ITRReturn).filter(ITRReturn.firm_id == fid).order_by(ITRReturn.id).all()
    return {
        "firm_id": fid,
        "stages": RETURN_STAGES,
        "returns": [
            {
                "id": r.id, "client_id": r.client_id, "client_name": r.client_name,
                "tax_year_id": r.tax_year_id, "form_type": r.form_type, "regime": r.regime,
                "status": r.status, "completion_pct": r.completion_pct, "fee_inr": r.fee_inr,
                "evidence_ref": r.evidence_ref,
            }
            for r in rows
        ],
    }


class UpdateReturnReq(BaseModel):
    status: str
    evidence_ref: Optional[str] = None
    completion_pct: Optional[int] = None


@router.patch("/returns/{return_id}")
def update_return_status(return_id: str, req: UpdateReturnReq, user=Depends(get_current_user), db: Session = Depends(get_db)):
    if req.status not in RETURN_STAGES:
        raise HTTPException(status_code=400, detail=f"Invalid status '{req.status}'.")
    r = db.query(ITRReturn).filter(ITRReturn.id == return_id, ITRReturn.firm_id == user["firm_id"]).first()
    if not r:
        raise HTTPException(status_code=404, detail="Return record not found in your firm workspace.")
    if req.status in ("Filed Externally", "Verification Confirmed") and not (req.evidence_ref or r.evidence_ref).strip():
        raise HTTPException(status_code=400, detail="Supporting evidence / acknowledgement reference is required before marking as Filed Externally or Verification Confirmed.")
    r.status = req.status
    if req.evidence_ref:
        r.evidence_ref = req.evidence_ref.strip()
    if req.completion_pct is not None:
        r.completion_pct = max(0, min(100, req.completion_pct))
    db.add(AuditLog(firm_id=user["firm_id"], actor_email=user["email"], action=f"RETURN_STATUS:{req.status}", target=return_id))
    db.commit()
    return {"id": r.id, "status": r.status, "evidence_ref": r.evidence_ref, "completion_pct": r.completion_pct}


@router.get("/compliance/deadlines")
def get_deadlines(tax_year_id: str = Query("TY2026-27")):
    rule = get_tax_year_rule(tax_year_id)
    return {"tax_year_id": tax_year_id, "legislation": rule["legislation"], "deadlines": rule["deadlines"]}


@router.get("/compliance/tasks")
def list_tasks(user=Depends(get_optional_user), db: Session = Depends(get_db)):
    fid = _firm_scope(user)
    rows = db.query(ComplianceTask).filter(ComplianceTask.firm_id == fid).order_by(ComplianceTask.due_date).all()
    return {"tasks": [{"id": t.id, "title": t.title, "due_date": t.due_date, "priority": t.priority, "status": t.status} for t in rows]}


@router.get("/compliance/calendar.ics", response_class=PlainTextResponse)
def export_ics(tax_year_id: str = Query("TY2026-27")):
    rule = get_tax_year_rule(tax_year_id)
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//TaxLedger//Compliance Calendar//EN"]
    for d in rule["deadlines"]:
        dt = d["date"].replace("-", "")
        lines += [
            "BEGIN:VEVENT",
            f"UID:{tax_year_id}-{d['id']}@taxledger.demo",
            f"DTSTART;VALUE=DATE:{dt}",
            f"SUMMARY:{d['title']} ({tax_year_id})",
            f"DESCRIPTION:{d['applies_to']}",
            "END:VEVENT",
        ]
    lines.append("END:VCALENDAR")
    return PlainTextResponse("\r\n".join(lines), media_type="text/calendar", headers={"Content-Disposition": f"attachment; filename=taxledger-{tax_year_id}-deadlines.ics"})


@router.get("/analytics/overview")
def analytics_overview(user=Depends(get_optional_user), db: Session = Depends(get_db)):
    fid = _firm_scope(user)
    clients = db.query(Client).filter(Client.firm_id == fid).all()
    returns = db.query(ITRReturn).filter(ITRReturn.firm_id == fid).all()
    status_counts = Counter(r.status for r in returns)
    regime_counts = Counter(c.preferred_regime for c in clients)
    assoc_counts = Counter(c.assigned_associate for c in clients)
    form_counts = Counter(r.form_type for r in returns)
    total_fees = sum(c.fee_inr for c in clients)
    collected_fees = sum(c.fee_inr for c in clients if c.payment_status == "Paid")
    est_tax_pool = sum(max(0, int((c.gross_income_est - 1275000) * 0.14)) for c in clients)
    est_refund_pool = sum(int(c.gross_income_est * 0.015) for c in clients if c.gross_income_est <= 1275000)
    pending = sum(1 for r in returns if r.status not in ("Filed Externally", "Verification Confirmed"))

    return {
        "firm_id": fid,
        "kpis": {
            "total_clients": len(clients),
            "pending_returns": pending,
            "filed_returns": len(returns) - pending,
            "est_tax_liability": est_tax_pool,
            "est_refunds": est_refund_pool,
            "total_fees": total_fees,
            "collected_fees": collected_fees,
            "avg_completion_pct": round(sum(r.completion_pct for r in returns) / len(returns)) if returns else 0,
        },
        "regime_distribution": [{"name": "New Regime", "value": regime_counts.get("new", 0)}, {"name": "Old Regime", "value": regime_counts.get("old", 0)}],
        "status_breakdown": [{"stage": s, "count": status_counts.get(s, 0)} for s in RETURN_STAGES],
        "form_distribution": [{"form": k, "count": v} for k, v in sorted(form_counts.items())],
        "associate_workload": [{"name": k, "clients": v} for k, v in assoc_counts.items()],
        "monthly_revenue": [
            {"month": "Apr", "billed": 32000, "collected": 28000},
            {"month": "May", "billed": 48000, "collected": 41000},
            {"month": "Jun", "billed": 74000, "collected": 63000},
            {"month": "Jul", "billed": 112000, "collected": 94000},
            {"month": "Aug", "billed": 68000, "collected": 59000},
            {"month": "Sep", "billed": 54000, "collected": 48000},
        ],
    }


@router.get("/admin/rules")
def list_rule_versions(db: Session = Depends(get_db)):
    rows = db.query(TaxRuleVersion).order_by(TaxRuleVersion.tax_year_id.desc()).all()
    logs = db.query(AuditLog).order_by(AuditLog.id.desc()).limit(12).all()
    return {
        "lifecycle_stages": LIFECYCLE_STAGES,
        "rules": [
            {
                "id": r.id, "tax_year_id": r.tax_year_id, "legislation": r.legislation,
                "version": r.version, "lifecycle_status": r.lifecycle_status,
                "source_url": r.source_url, "verified_date": r.verified_date, "notes": r.notes,
            }
            for r in rows
        ],
        "audit_logs": [
            {"id": l.id, "firm_id": l.firm_id, "actor": l.actor_email, "action": l.action, "target": l.target, "at": l.created_at.isoformat()}
            for l in logs
        ],
    }


class RuleStatusReq(BaseModel):
    lifecycle_status: str


@router.patch("/admin/rules/{rule_id}")
def update_rule_status(
    rule_id: str,
    req: RuleStatusReq,
    user=Depends(require_roles("firm_admin")),
    db: Session = Depends(get_db),
):
    if req.lifecycle_status not in LIFECYCLE_STAGES:
        raise HTTPException(status_code=400, detail="Invalid lifecycle status.")
    r = db.query(TaxRuleVersion).filter(TaxRuleVersion.id == rule_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Rule version not found.")
    r.lifecycle_status = req.lifecycle_status
    db.add(AuditLog(firm_id=user["firm_id"], actor_email=user["email"], action=f"RULE_LIFECYCLE:{req.lifecycle_status}", target=rule_id))
    db.commit()
    return {"id": r.id, "lifecycle_status": r.lifecycle_status}