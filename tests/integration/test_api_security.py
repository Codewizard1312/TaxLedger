"""Integration & security tests: API endpoints, RBAC, tenant isolation, PDF/XLSX exports, doc parsing."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "apps" / "api"))
for pkg in ("tax-rules", "tax-engine", "itr-schema", "document-parser", "validation", "analytics"):
    sys.path.insert(0, str(ROOT / "packages" / pkg))

from fastapi.testclient import TestClient
from app.main import app


def test_full_api_and_security_suite():
    with TestClient(app) as client:
        # 1. Health
        h = client.get("/api/health")
        assert h.status_code == 200
        assert "TY2026-27" in h.json()["supported_years"]

        # 2. Tax calculate & compare
        calc = client.post("/api/tax/calculate", json={"tax_year_id": "TY2026-27", "regime": "new", "gross_salary": 1275000})
        assert calc.status_code == 200
        assert calc.json()["total_tax_liability"] == "0"

        comp = client.post("/api/tax/compare", json={"tax_year_id": "TY2026-27", "gross_salary": 2400000})
        assert comp.status_code == 200
        assert comp.json()["recommended_regime"] == "new"

        # 3. Authentication & strict cross-tenant isolation
        login1 = client.post("/api/auth/login", json={"email": "ca@taxledger.demo", "password": "Demo1234!"})
        assert login1.status_code == 200
        t1 = {"Authorization": f"Bearer {login1.json()['access_token']}"}

        login2 = client.post("/api/auth/login", json={"email": "ca2@taxledger.demo", "password": "Demo1234!"})
        assert login2.status_code == 200
        t2 = {"Authorization": f"Bearer {login2.json()['access_token']}"}

        c1 = client.get("/api/clients", headers=t1).json()["clients"]
        assert len(c1) > 0
        assert c1[0]["firm_id"] == "FIRM-001"
        assert "***" in c1[0]["pan_masked"]

        # Cross-tenant access attempt by Firm 2 on Firm 1 client MUST fail (404)
        cross = client.get(f"/api/clients/{c1[0]['id']}", headers=t2)
        assert cross.status_code == 404

        # RBAC: non-admin CA cannot mutate rule lifecycle
        rbac_fail = client.patch("/api/admin/rules/RULE-TY2026-27-v1", json={"lifecycle_status": "Archived"}, headers=t1)
        assert rbac_fail.status_code == 403

        # Evidence gate on Filed Externally
        r1 = client.get("/api/returns", headers=t1).json()["returns"]
        unfiled = next(r for r in r1 if r["status"] not in ("Filed Externally", "Verification Confirmed"))
        gate = client.patch(f"/api/returns/{unfiled['id']}", json={"status": "Filed Externally", "evidence_ref": ""}, headers=t1)
        assert gate.status_code == 400

        # 4. Document upload & PyMuPDF extraction on real generated synthetic Form 16 PDF
        pdf_path = next((ROOT / "data" / "synthetic" / "documents").glob("demo_form16_06_*.pdf"))
        with pdf_path.open("rb") as f:
            up = client.post("/api/documents/parse", files={"file": (pdf_path.name, f, "application/pdf")})
        assert up.status_code == 200
        doc = up.json()
        assert doc["document_type"] == "Form 16 (Part A/B)"
        assert doc["review_required"] is True
        assert len(doc["extracted_fields"]) >= 3

        # Invalid upload rejected
        bad = client.post("/api/documents/parse", files={"file": ("malware.exe", b"MZ", "application/octet-stream")})
        assert bad.status_code == 400

        # 5. PDF & XLSX exports
        pdf_rep = client.post("/api/reports/computation-pdf", json={"tax_year_id": "TY2026-27", "gross_salary": 2400000})
        assert pdf_rep.status_code == 200 and pdf_rep.content[:4] == b"%PDF"

        xlsx_rep = client.post("/api/reports/computation-xlsx", json={"tax_year_id": "TY2026-27", "gross_salary": 2400000})
        assert xlsx_rep.status_code == 200 and xlsx_rep.content[:2] == b"PK"

        # 6. ICS calendar & RAG assistant
        ics = client.get("/api/compliance/calendar.ics?tax_year_id=TY2026-27")
        assert ics.status_code == 200 and "BEGIN:VCALENDAR" in ics.text

        ans = client.post("/api/assistant/query", json={"query": "What is the 87A rebate threshold?", "tax_year_id": "TY2026-27"})
        assert ans.status_code == 200 and len(ans.json()["citations"]) >= 1