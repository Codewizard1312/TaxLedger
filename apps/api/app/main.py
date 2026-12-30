"""TaxLedger FastAPI application entrypoint."""
from __future__ import annotations

import sys
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

ROOT = Path(__file__).resolve().parents[3]
for pkg in ("tax-rules", "tax-engine", "itr-schema", "document-parser", "validation", "analytics"):
    p = str(ROOT / "packages" / pkg)
    if p not in sys.path:
        sys.path.insert(0, p)

from app.core.config import CORS_ORIGINS, DEMO_MODE
from app.core.database import Base, SessionLocal, engine
from app.core.seed import seed_database
from app.routers import auth, documents, practice, reports, tax


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="TaxLedger API",
    version="1.0.0",
    description="Enterprise Indian Taxation, ITR Preparation & CA Practice Management API (Demo — Synthetic Data Only).",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS + ["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_security_headers(request, call_next):
    resp = await call_next(request)
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "DENY"
    resp.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return resp


app.include_router(auth.router)
app.include_router(tax.router)
app.include_router(practice.router)
app.include_router(documents.router)
app.include_router(reports.router)


@app.get("/api/health", tags=["Health"])
def health():
    return {
        "status": "ok",
        "service": "TaxLedger API",
        "version": "1.0.0",
        "demo_mode": DEMO_MODE,
        "supported_years": ["FY2023-24", "FY2024-25", "FY2025-26", "TY2026-27"],
    }


@app.get("/", tags=["Health"])
def root():
    return {"message": "TaxLedger API is running. Visit /docs for OpenAPI documentation."}
# Ensure schema and demo seed exist even in serverless runtimes that skip ASGI lifespan
Base.metadata.create_all(bind=engine)
_init_db = SessionLocal()
try:
    seed_database(_init_db)
finally:
    _init_db.close()