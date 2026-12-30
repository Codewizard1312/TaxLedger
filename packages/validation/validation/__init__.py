"""Validation and privacy masking utilities for TaxLedger."""
from __future__ import annotations

import re

PAN_RE = re.compile(r"^[A-Z]{5}[0-9]{4}[A-Z]$")
TAN_RE = re.compile(r"^[A-Z]{4}[0-9]{5}[A-Z]$")
ALLOWED_UPLOAD_EXTS = {".pdf", ".csv", ".xlsx", ".xls", ".txt", ".json"}
MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB


def is_valid_pan(pan: str) -> bool:
    return bool(PAN_RE.match((pan or "").strip().upper()))


def is_valid_tan(tan: str) -> bool:
    return bool(TAN_RE.match((tan or "").strip().upper()))


def mask_pan(pan: str | None) -> str:
    if not pan:
        return "—"
    s = pan.strip().upper()
    if len(s) != 10:
        return "****"
    return f"{s[:2]}***{s[5:7]}**{s[-1]}"


def mask_email(email: str | None) -> str:
    if not email or "@" not in email:
        return "—"
    local, dom = email.split("@", 1)
    if len(local) <= 2:
        return f"*@{dom}"
    return f"{local[0]}{'*' * min(4, len(local) - 2)}{local[-1]}@{dom}"


def mask_phone(phone: str | None) -> str:
    if not phone:
        return "—"
    digits = re.sub(r"\D", "", phone)
    if len(digits) < 4:
        return "****"
    return f"{'*' * (len(digits) - 4)}{digits[-4:]}"


def sanitize_filename(filename: str) -> str:
    clean = re.sub(r"[^a-zA-Z0-9._-]", "_", filename or "document")
    return clean[-120:]


def validate_upload(filename: str, size_bytes: int) -> tuple[bool, str]:
    ext = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in ALLOWED_UPLOAD_EXTS:
        return False, f"Unsupported file type '{ext}'. Allowed: {', '.join(sorted(ALLOWED_UPLOAD_EXTS))}."
    if size_bytes <= 0:
        return False, "Uploaded file is empty."
    if size_bytes > MAX_UPLOAD_BYTES:
        return False, "File exceeds maximum 10 MB limit."
    return True, "OK"