import json
import os
import re
from typing import Any, Dict

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from app.schemas.inquiry import InquiryIntelligenceResponse, InquiryRequest

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

TRIAGE_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            (
                "You are a clinic triage AI. Return ONLY valid JSON with keys: "
                "urgency_level (emergency|high|medium|low), "
                "recommended_department (string), "
                "summary (max 160 chars), "
                "booking_ready (boolean). No markdown."
            ),
        ),
        (
            "human",
            "Name: {patient_name}\nSymptoms: {symptoms}\nPreferred Date: {preferred_date}",
        ),
    ]
)


def _build_llm() -> ChatOpenAI:
    api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not api_key:
        raise ValueError("OPENROUTER_API_KEY is missing")

    model = os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini").strip()
    headers: Dict[str, str] = {}
    if os.getenv("OPENROUTER_SITE_URL"):
        headers["HTTP-Referer"] = os.getenv("OPENROUTER_SITE_URL", "").strip()
    if os.getenv("OPENROUTER_APP_NAME"):
        headers["X-Title"] = os.getenv("OPENROUTER_APP_NAME", "").strip()

    return ChatOpenAI(
        model=model,
        api_key=api_key,
        base_url=OPENROUTER_BASE_URL,
        temperature=0.1,
        default_headers=headers or None,
    )


def _parse_json_response(text: str) -> Dict[str, Any]:
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip(), flags=re.IGNORECASE)
    return json.loads(cleaned)


def _fallback_response(payload: InquiryRequest) -> InquiryIntelligenceResponse:
    symptoms_lower = payload.symptoms.lower()
    is_emergency = any(k in symptoms_lower for k in ("chest pain", "bleeding", "stroke"))
    return InquiryIntelligenceResponse(
        patient_name=payload.patient_name,
        urgency_level="emergency" if is_emergency else "medium",
        recommended_department="Emergency Care" if is_emergency else "General Medicine",
        summary=payload.symptoms[:120],
        booking_ready=not is_emergency,
    )


def analyze_inquiry(payload: InquiryRequest) -> InquiryIntelligenceResponse:
    try:
        llm = _build_llm()
        chain = TRIAGE_PROMPT | llm | StrOutputParser()
        raw_text = chain.invoke(
            {
                "patient_name": payload.patient_name,
                "symptoms": payload.symptoms,
                "preferred_date": payload.preferred_date or "Not specified",
            }
        )
        data = _parse_json_response(raw_text)

        return InquiryIntelligenceResponse(
            patient_name=payload.patient_name,
            urgency_level=str(data.get("urgency_level", "medium")).lower(),
            recommended_department=str(data.get("recommended_department", "General Medicine")),
            summary=str(data.get("summary", payload.symptoms[:120])),
            booking_ready=bool(data.get("booking_ready", True)),
        )
    except Exception:
        return _fallback_response(payload)




        