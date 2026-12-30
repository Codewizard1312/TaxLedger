"""Document intelligence upload, extraction, human-review confirmation, and AIS reconciliation."""
from __future__ import annotations

import json

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_optional_user
from app.models import DocumentRecord
from document_parser import parse_document_bytes
from validation import sanitize_filename, validate_upload

router = APIRouter(prefix="/api", tags=["Documents & Reconciliation"])


@router.post("/documents/parse")
async def parse_document(file: UploadFile = File(...), user=Depends(get_optional_user), db: Session = Depends(get_db)):
    raw = await file.read()
    safe_name = sanitize_filename(file.filename or "upload.pdf")
    ok, msg = validate_upload(safe_name, len(raw))
    if not ok:
        raise HTTPException(status_code=400, detail=msg)
    result = parse_document_bytes(raw, safe_name)
    firm_id = (user or {}).get("firm_id", "FIRM-001")
    rec = DocumentRecord(
        firm_id=firm_id, filename=safe_name, document_type=result["document_type"],
        confidence=str(result["classification_confidence"]),
        review_status="Pending Review", extracted_json=json.dumps(result["extracted_fields"]),
        uploaded_by=(user or {}).get("email", "guest-demo"),
    )
    db.add(rec)
    db.commit()
    db.refresh(rec)
    result["record_id"] = rec.id
    return result


@router.get("/documents")
def list_documents(user=Depends(get_optional_user), db: Session = Depends(get_db)):
    firm_id = (user or {}).get("firm_id", "FIRM-001")
    rows = db.query(DocumentRecord).filter(DocumentRecord.firm_id == firm_id).order_by(DocumentRecord.id.desc()).limit(25).all()
    return {
        "documents": [
            {
                "id": r.id, "filename": r.filename, "document_type": r.document_type,
                "confidence": r.confidence, "review_status": r.review_status,
                "uploaded_by": r.uploaded_by, "created_at": r.created_at.isoformat(),
                "extracted_fields": json.loads(r.extracted_json or "[]"),
            }
            for r in rows
        ]
    }


class ConfirmDocReq(BaseModel):
    review_status: str = "Confirmed by User"


@router.patch("/documents/{doc_id}/confirm")
def confirm_document(doc_id: int, req: ConfirmDocReq, user=Depends(get_optional_user), db: Session = Depends(get_db)):
    firm_id = (user or {}).get("firm_id", "FIRM-001")
    rec = db.query(DocumentRecord).filter(DocumentRecord.id == doc_id, DocumentRecord.firm_id == firm_id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Document not found in your firm workspace.")
    rec.review_status = req.review_status
    db.commit()
    return {"id": rec.id, "review_status": rec.review_status}


@router.get("/reconciliation/ais")
def get_ais_reconciliation():
    # Representative synthetic AIS / Form 26AS comparison dataset
    rows = [
        {"id": "AIS-01", "category": "Salary (Sec 192)", "source": "Apex InfoSystems Pvt Ltd", "declared": 1850000, "ais_reported": 1850000, "tds_26as": 168000, "status": "Matched", "note": "Matches Form 16 Part A & B"},
        {"id": "AIS-02", "category": "Savings Interest", "source": "State Demo Bank", "declared": 12400, "ais_reported": 18950, "tds_26as": 0, "status": "Missing Income", "note": "₹6,550 interest reported in AIS not declared"},
        {"id": "AIS-03", "category": "FD Interest (194A)", "source": "Bharat Urban Bank", "declared": 65000, "ais_reported": 65000, "tds_26as": 6500, "status": "Matched", "note": "10% TDS reflected in Form 26AS"},
        {"id": "AIS-04", "category": "Dividend Income", "source": "Demo Corp Equity", "declared": 0, "ais_reported": 14200, "tds_26as": 1420, "status": "Tax Credit Mismatch", "note": "Dividend & ₹1,420 TDS pending addition"},
        {"id": "AIS-05", "category": "SFT Equity Sale", "source": "Demo Securities Broker", "declared": 420000, "ais_reported": 420000, "tds_26as": 0, "status": "Review Required", "note": "Gross sale consideration only — verify cost of acquisition"},
        {"id": "AIS-06", "category": "Advance Tax", "source": "Self-Paid Challan 280", "declared": 45000, "ais_reported": 45000, "tds_26as": 45000, "status": "Matched", "note": "Challan verified"},
    ]
    return {"items": rows, "disclaimer": "Synthetic demo reconciliation. Do not treat every AIS line automatically as taxable income."}