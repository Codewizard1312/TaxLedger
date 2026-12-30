"""SQLAlchemy relational models for multi-tenant CA practice management."""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


def _now():
    return datetime.now(timezone.utc)


class Firm(Base):
    __tablename__ = "firms"
    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    name: Mapped[str] = mapped_column(String(160))
    city: Mapped[str] = mapped_column(String(80), default="Mumbai")
    state: Mapped[str] = mapped_column(String(80), default="Maharashtra")
    email: Mapped[str] = mapped_column(String(160), default="")
    team_size: Mapped[int] = mapped_column(Integer, default=5)


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(160), unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(160))
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(40), default="taxpayer")
    firm_id: Mapped[str] = mapped_column(String(32), ForeignKey("firms.id"), index=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_now)


class Client(Base):
    __tablename__ = "clients"
    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    firm_id: Mapped[str] = mapped_column(String(32), ForeignKey("firms.id"), index=True)
    full_name: Mapped[str] = mapped_column(String(160), index=True)
    pan: Mapped[str] = mapped_column(String(16))
    age: Mapped[int] = mapped_column(Integer, default=32)
    category: Mapped[str] = mapped_column(String(32), default="individual")
    residential_status: Mapped[str] = mapped_column(String(24), default="resident")
    city: Mapped[str] = mapped_column(String(80), default="Mumbai")
    state: Mapped[str] = mapped_column(String(80), default="Maharashtra")
    tax_year_id: Mapped[str] = mapped_column(String(24), default="TY2026-27")
    preferred_regime: Mapped[str] = mapped_column(String(12), default="new")
    email: Mapped[str] = mapped_column(String(160), default="")
    employer: Mapped[str] = mapped_column(String(160), default="")
    return_status: Mapped[str] = mapped_column(String(48), default="New Client")
    assigned_associate: Mapped[str] = mapped_column(String(120), default="Ananya Iyer")
    gross_income_est: Mapped[int] = mapped_column(Integer, default=1275000)
    fee_inr: Mapped[int] = mapped_column(Integer, default=5500)
    payment_status: Mapped[str] = mapped_column(String(24), default="Pending")
    notes: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_now)


class ITRReturn(Base):
    __tablename__ = "itr_returns"
    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    firm_id: Mapped[str] = mapped_column(String(32), ForeignKey("firms.id"), index=True)
    client_id: Mapped[str] = mapped_column(String(32), ForeignKey("clients.id"), index=True)
    client_name: Mapped[str] = mapped_column(String(160))
    tax_year_id: Mapped[str] = mapped_column(String(24), default="TY2026-27")
    form_type: Mapped[str] = mapped_column(String(16), default="ITR-1")
    regime: Mapped[str] = mapped_column(String(12), default="new")
    status: Mapped[str] = mapped_column(String(48), default="New Client")
    completion_pct: Mapped[int] = mapped_column(Integer, default=20)
    fee_inr: Mapped[int] = mapped_column(Integer, default=5500)
    evidence_ref: Mapped[str] = mapped_column(String(160), default="")
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=_now)


class ComplianceTask(Base):
    __tablename__ = "compliance_tasks"
    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    firm_id: Mapped[str] = mapped_column(String(32), ForeignKey("firms.id"), index=True)
    title: Mapped[str] = mapped_column(String(200))
    due_date: Mapped[str] = mapped_column(String(24))
    priority: Mapped[str] = mapped_column(String(16), default="Medium")
    status: Mapped[str] = mapped_column(String(24), default="Open")


class DocumentRecord(Base):
    __tablename__ = "document_records"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    firm_id: Mapped[str] = mapped_column(String(32), ForeignKey("firms.id"), index=True)
    filename: Mapped[str] = mapped_column(String(200))
    document_type: Mapped[str] = mapped_column(String(80))
    confidence: Mapped[str] = mapped_column(String(16), default="0.00")
    review_status: Mapped[str] = mapped_column(String(32), default="Pending Review")
    extracted_json: Mapped[str] = mapped_column(Text, default="{}")
    uploaded_by: Mapped[str] = mapped_column(String(120), default="demo")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_now)


class TaxRuleVersion(Base):
    __tablename__ = "tax_rule_versions"
    id: Mapped[str] = mapped_column(String(40), primary_key=True)
    tax_year_id: Mapped[str] = mapped_column(String(24), index=True)
    legislation: Mapped[str] = mapped_column(String(80))
    version: Mapped[str] = mapped_column(String(64))
    lifecycle_status: Mapped[str] = mapped_column(String(24), default="Published")
    source_url: Mapped[str] = mapped_column(String(240))
    verified_date: Mapped[str] = mapped_column(String(24))
    notes: Mapped[str] = mapped_column(Text, default="")


class AuditLog(Base):
    __tablename__ = "audit_logs"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    firm_id: Mapped[str] = mapped_column(String(32), index=True)
    actor_email: Mapped[str] = mapped_column(String(160))
    action: Mapped[str] = mapped_column(String(120))
    target: Mapped[str] = mapped_column(String(160), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_now)