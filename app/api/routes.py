


from typing import List, Optional
from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel
from app.core.security import create_access_token, decode_access_token
from app.schemas.inquiry import InquiryIntelligenceResponse, InquiryRequest
from app.services.inquiry_ai import analyze_inquiry

router = APIRouter(prefix="/api/v1", tags=["clinic-api"])

# In-memory store for learning/testing before connecting a real DB
PATIENT_RECORDS: List[dict] = []


class LoginRequest(BaseModel):
    username: str
    password: str


def get_current_admin(authorization: Optional[str] = Header(default=None)) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid Bearer token",
        )
    token = authorization.removeprefix("Bearer ").strip()
    subject = decode_access_token(token)
    if not subject:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token is invalid or expired",
        )
    return subject


@router.post("/auth/login")
def login(credentials: LoginRequest):
    # Simple demo check for local testing
    if credentials.username != "admin" or credentials.password != "clinic123":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )
    token = create_access_token(subject=credentials.username)
    return {"access_token": token, "token_type": "bearer"}


@router.post("/inquiries/analyze", response_model=InquiryIntelligenceResponse)
def analyze_patient_inquiry(
    payload: InquiryRequest,
    _admin: str = Depends(get_current_admin),
):
    result = analyze_inquiry(payload)
    PATIENT_RECORDS.append(
        {
            "id": len(PATIENT_RECORDS) + 1,
            "phone": payload.phone,
            "preferred_date": payload.preferred_date,
            **result.model_dump(),
        }
    )
    return result


@router.get("/admin/patients")
def list_patients(
    urgency: Optional[str] = None,
    _admin: str = Depends(get_current_admin),
):
    if urgency:
        return [r for r in PATIENT_RECORDS if r["urgency_level"].lower() == urgency.lower()]
    return PATIENT_RECORDS



    