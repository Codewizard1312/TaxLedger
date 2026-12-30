"""Intelligent financial document classifier and extractor (PyMuPDF, PDFPlumber, Pandas)."""
from __future__ import annotations

import io
import re
from decimal import Decimal
from typing import Any

import pandas as pd

try:
    import pymupdf as fitz  # PyMuPDF
except Exception:
    fitz = None

try:
    import pdfplumber
except Exception:
    pdfplumber = None


DOC_SIGNATURES: dict[str, list[str]] = {
    "Form 16 (Part A/B)": ["form no. 16", "form 16", "salary paid", "section 192", "deductor", "certificate under section 203"],
    "Form 16A": ["form 16a", "non-salary", "section 194", "quarterly statement"],
    "Form 26AS": ["form 26as", "annual tax statement", "traces", "part i - details of tax deducted"],
    "AIS / TIS": ["annual information statement", "taxpayer information summary", "ais", "sft-", "tds/tcs information"],
    "Salary Slip": ["payslip", "pay slip", "basic pay", "hra", "net pay", "gross earnings"],
    "Bank Interest Certificate": ["interest certificate", "savings account", "fixed deposit", "term deposit"],
    "Home Loan Certificate": ["housing loan", "provisional interest certificate", "principal repaid", "home loan"],
    "Capital Gains Statement": ["capital gains", "realized gain", "stcg", "ltcg", "isin", "broker"],
    "Investment Proof": ["80c", "ppf", "elss", "life insurance", "nps", "80d", "health insurance"],
}

FIELD_PATTERNS: list[tuple[str, str, str]] = [
    ("pan", "PAN", r"\b([A-Z]{5}[0-9]{4}[A-Z])\b"),
    ("tan", "TAN", r"\b([A-Z]{4}[0-9]{5}[A-Z])\b"),
    ("gross_salary", "Gross Salary", r"(?:gross\s*salary|total\s*salary|salary\s*paid)[:\s₹Rs.]*([0-9,]+(?:\.[0-9]{1,2})?)"),
    ("tds_deducted", "TDS Deducted", r"(?:total\s*tax\s*deducted|tds\s*deducted|tax\s*deducted\s*at\s*source)[:\s₹Rs.]*([0-9,]+(?:\.[0-9]{1,2})?)"),
    ("standard_deduction", "Standard Deduction", r"(?:standard\s*deduction)[:\s₹Rs.]*([0-9,]+(?:\.[0-9]{1,2})?)"),
    ("savings_interest", "Savings Interest", r"(?:savings?\s*(?:account|bank)?\s*interest)[:\s₹Rs.]*([0-9,]+(?:\.[0-9]{1,2})?)"),
    ("fd_interest", "FD Interest", r"(?:fixed\s*deposit\s*interest|fd\s*interest|term\s*deposit\s*interest)[:\s₹Rs.]*([0-9,]+(?:\.[0-9]{1,2})?)"),
    ("home_loan_interest", "Home Loan Interest", r"(?:interest\s*(?:on|payable|paid)\s*(?:housing|home)?\s*loan)[:\s₹Rs.]*([0-9,]+(?:\.[0-9]{1,2})?)"),
    ("sec_80c", "80C Investment", r"(?:80c|ppf|elss|lic\s*premium)[:\s₹Rs.]*([0-9,]+(?:\.[0-9]{1,2})?)"),
    ("sec_80d", "80D Health Insurance", r"(?:80d|health\s*insurance\s*premium)[:\s₹Rs.]*([0-9,]+(?:\.[0-9]{1,2})?)"),
    ("stcg", "STCG Amount", r"(?:short[\s-]*term\s*capital\s*gain|stcg)[:\s₹Rs.]*([0-9,]+(?:\.[0-9]{1,2})?)"),
    ("ltcg", "LTCG Amount", r"(?:long[\s-]*term\s*capital\s*gain|ltcg)[:\s₹Rs.]*([0-9,]+(?:\.[0-9]{1,2})?)"),
]


def classify_document(text: str, filename: str = "") -> tuple[str, float]:
    hay = (filename + " " + text).lower()
    best_label = "General Financial Document"
    best_score = 0
    for label, kws in DOC_SIGNATURES.items():
        score = sum((6 if kw.startswith(("form ", "annual information", "salary slip")) else 1) for kw in kws if kw in hay)
        if score > best_score:
            best_score = score
            best_label = label
    confidence = min(0.96, 0.45 + 0.14 * best_score) if best_score > 0 else 0.32
    return best_label, round(confidence, 2)


def _extract_pages_from_pdf(data: bytes) -> list[tuple[int, str]]:
    pages: list[tuple[int, str]] = []
    if fitz is not None:
        doc = fitz.open(stream=data, filetype="pdf")
        try:
            for i, page in enumerate(doc, start=1):
                pages.append((i, page.get_text("text") or ""))
        finally:
            doc.close()
    elif pdfplumber is not None:
        with pdfplumber.open(io.BytesIO(data)) as pdf:
            for i, p in enumerate(pdf.pages, start=1):
                pages.append((i, p.extract_text() or ""))
    return pages


def _extract_fields_from_pages(pages: list[tuple[int, str]], filename: str) -> list[dict[str, Any]]:
    fields: list[dict[str, Any]] = []
    seen_keys: set[str] = set()
    for page_no, text in pages:
        for key, label, pattern in FIELD_PATTERNS:
            if key in seen_keys:
                continue
            flags = re.IGNORECASE if key not in ("pan", "tan") else 0
            m = re.search(pattern, text, flags=flags)
            if m:
                raw_val = m.group(1).strip()
                clean_val = raw_val.replace(",", "") if key not in ("pan", "tan") else raw_val
                conf = 0.91 if key in ("pan", "tan") else 0.78
                if key not in ("pan", "tan"):
                    try:
                        Decimal(clean_val)
                    except Exception:
                        continue
                fields.append({
                    "field_key": key,
                    "label": label,
                    "value": clean_val,
                    "source_document": filename,
                    "page_reference": f"Page {page_no}",
                    "confidence": conf,
                    "validation_status": "Pending Human Review",
                    "requires_review": True,
                })
                seen_keys.add(key)
    return fields


def parse_document_bytes(data: bytes, filename: str) -> dict[str, Any]:
    ext = ("." + filename.rsplit(".", 1)[-1].lower()) if "." in filename else ""
    warnings: list[str] = []
    pages: list[tuple[int, str]] = []
    tabular_preview: list[dict[str, Any]] = []

    if ext == ".pdf":
        pages = _extract_pages_from_pdf(data)
        if not any(t.strip() for _, t in pages):
            warnings.append("No embedded text detected in PDF. Scanned PDFs require OCR (Tesseract) when installed in the runtime environment.")
    elif ext in (".csv", ".xlsx", ".xls"):
        try:
            df = pd.read_csv(io.BytesIO(data)) if ext == ".csv" else pd.read_excel(io.BytesIO(data))
            df = df.head(50).fillna("")
            tabular_preview = df.to_dict(orient="records")
            pages = [(1, df.to_string())]
        except Exception as exc:
            warnings.append(f"Tabular parse error: {exc}")
    else:
        text = data.decode("utf-8", errors="ignore")
        pages = [(1, text)]

    full_text = "\n".join(t for _, t in pages)
    doc_type, doc_conf = classify_document(full_text, filename)
    fields = _extract_fields_from_pages(pages, filename)
    if not fields:
        warnings.append("No structured fields matched automatically. Please enter or verify values manually before applying.")

    return {
        "filename": filename,
        "document_type": doc_type,
        "classification_confidence": doc_conf,
        "page_count": len(pages),
        "extracted_fields": fields,
        "tabular_preview": tabular_preview[:15],
        "review_required": True,
        "warnings": warnings,
        "text_snippet": full_text[:600],
    }