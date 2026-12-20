
from typing import Optional
from pydantic import BaseModel, Field

class InquiryRequest(BaseModel):
    patient_name: str = Field(..., min_length=2, max_length=120)
    phone: str = Field(..., min_length=6, max_length=30)
    symptoms: str = Field(..., min_length=5, max_length=2000)
    preferred_date: Optional[str] = Field(default=None, max_length=40)

class InquiryIntelligenceResponse(BaseModel):
    patient_name: str
    urgency_level: str
    recommended_department: str
    summary: str
    booking_ready: bool    
























