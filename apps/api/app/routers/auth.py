"""Authentication and RBAC demo role endpoints."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import create_access_token, get_current_user, hash_password, verify_password
from app.core.seed import DEMO_ACCOUNTS
from app.models import AuditLog, User

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


class LoginReq(BaseModel):
    email: EmailStr
    password: str


class RegisterReq(BaseModel):
    email: EmailStr
    full_name: str
    password: str
    role: str = "taxpayer"
    firm_id: str = "FIRM-001"


@router.get("/demo-accounts")
def demo_accounts():
    return [
        {"email": e, "full_name": n, "role": r, "firm_id": fid, "demo_password_hint": "Demo1234!"}
        for e, _pw, n, r, fid in DEMO_ACCOUNTS
    ]


@router.post("/login")
def login(req: LoginReq, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == req.email.lower()).first()
    if not user or not verify_password(req.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password.")
    token = create_access_token({
        "sub": str(user.id), "email": user.email, "name": user.full_name,
        "role": user.role, "firm_id": user.firm_id,
    })
    db.add(AuditLog(firm_id=user.firm_id, actor_email=user.email, action="LOGIN", target=user.role))
    db.commit()
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {"email": user.email, "full_name": user.full_name, "role": user.role, "firm_id": user.firm_id},
    }


@router.post("/register", status_code=201)
def register(req: RegisterReq, db: Session = Depends(get_db)):
    if req.role in ("firm_admin", "ca", "reviewer"):
        raise HTTPException(status_code=403, detail="Elevated roles cannot self-register in demo mode.")
    if db.query(User).filter(User.email == req.email.lower()).first():
        raise HTTPException(status_code=409, detail="Account already exists.")
    u = User(
        email=req.email.lower(), full_name=req.full_name.strip(),
        password_hash=hash_password(req.password), role="taxpayer", firm_id=req.firm_id,
    )
    db.add(u)
    db.commit()
    db.refresh(u)
    token = create_access_token({"sub": str(u.id), "email": u.email, "name": u.full_name, "role": u.role, "firm_id": u.firm_id})
    return {"access_token": token, "token_type": "bearer", "user": {"email": u.email, "full_name": u.full_name, "role": u.role, "firm_id": u.firm_id}}


@router.get("/me")
def me(user=Depends(get_current_user)):
    return user