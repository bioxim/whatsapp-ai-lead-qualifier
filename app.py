import os
from typing import Literal, Optional
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from google import genai
from google.genai import types

load_dotenv()

app = FastAPI(
    title="WhatsApp AI Lead Qualifier",
    description="Automated inbound WhatsApp lead scoring, structured extraction, and routing powered by Gemini.",
    version="1.0.0",
)

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

BUSINESS_NAME = os.getenv("BUSINESS_NAME", "Solates Digital Solutions")
BUSINESS_CONTEXT = os.getenv(
    "BUSINESS_CONTEXT",
    "AI process automation, custom dashboards, and digital workflows for businesses.",
)


# --- Input Schema (simula payload de webhook de WhatsApp) ---
class WhatsAppInboundMessage(BaseModel):
    sender_phone: str = Field(..., example="+5521999998888")
    sender_name: Optional[str] = Field(None, example="Carlos Silva")
    message_text: str = Field(
        ...,
        example="Oi! Tenho uma clínica com 4 atendentes e perdemos muitos orçamentos no WhatsApp. Quanto custa automatizar isso?",
    )


# --- Output Schema (Salida estructurada garantizada por Pydantic) ---
class LeadQualificationResult(BaseModel):
    detected_language: Literal["PT", "ES", "EN", "OTHER"]
    intent_category: Literal[
        "purchase_inquiry",
        "pricing_request",
        "technical_support",
        "partnership",
        "spam_or_irrelevant",
    ]
    lead_temperature: Literal["HOT", "WARM", "COLD", "DISQUALIFIED"]
    lead_score: int = Field(..., ge=0, le=100, description="Conversion probability score from 0 to 100")
    extracted_pain_point: str = Field(..., description="Core business problem or need identified")
    urgency_level: Literal["HIGH", "MEDIUM", "LOW"]
    recommended_routing: Literal["priority_sales_handoff", "nurture_sequence", "support_queue", "ignore"]
    reasoning: str = Field(..., description="Concise business justification for the score")
    suggested_whatsapp_reply: str = Field(
        ...,
        description="Natural, concise WhatsApp reply in the exact language of the sender, moving the conversation to the next step",
    )


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "whatsapp-ai-lead-qualifier"}


@app.post("/webhook/qualify", response_model=LeadQualificationResult)
def qualify_lead(payload: WhatsAppInboundMessage):
    if not os.getenv("GEMINI_API_KEY"):
        raise HTTPException(status_code=500, detail="GEMINI_API_KEY is not configured.")

    prompt = f"""
    You are an expert B2B/B2C Sales Operations & Lead Qualification AI for '{BUSINESS_NAME}'.
    Business offering: {BUSINESS_CONTEXT}.

    Analyze the following inbound WhatsApp message and qualify the lead accurately:
    - Sender Name: {payload.sender_name or "Unknown"}
    - Sender Phone: {payload.sender_phone}
    - Message: "{payload.message_text}"

    Scoring rules:
    - HOT (80-100): Clear business pain point, budget/pricing intent, or immediate need. Route to priority_sales_handoff.
    - WARM (50-79): Genuine interest or exploratory question, needs light discovery. Route to nurture_sequence.
    - COLD (20-49): Vague inquiry with low immediate intent. Route to nurture_sequence.
    - DISQUALIFIED (0-19): Spam, job seekers, or unrelated messages. Route to ignore.

    Write 'suggested_whatsapp_reply' in the SAME language as the incoming message, keeping it friendly, concise (max 3 short sentences), and ending with one clear qualifying question.
    """

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=LeadQualificationResult,
                temperature=0.2,
            ),
        )
        return LeadQualificationResult.model_validate_json(response.text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Qualification pipeline error: {str(e)}")