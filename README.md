# WhatsApp AI Lead Qualifier

An AI-powered inbound lead qualification and routing microservice built with **Python**, **FastAPI**, **Google Gemini SDK**, and **Pydantic**. 

Designed to eliminate slow response times and manual triage in high-volume WhatsApp channels by transforming unstructured customer messages into structured CRM-ready JSON payloads, lead scores, and tailored multilingual replies (PT/ES/EN).

## Business Problem & Impact
Businesses receiving dozens or hundreds of daily WhatsApp inquiries often lose high-intent buyers due to delayed replies and lack of prioritization. This pipeline automates the first touchpoint:
- **Structured Extraction:** Identifies core pain points, intent category, language, and urgency from free-form text.
- **Deterministic Lead Scoring:** Assigns a `0–100` score and temperature (`HOT`, `WARM`, `COLD`, `DISQUALIFIED`) with clear business reasoning.
- **Automated Routing:** Directs high-intent leads immediately to human sales closers while keeping exploratory inquiries in automated nurture flows.
- **Multilingual Reply Generation:** Drafts a natural, context-aware WhatsApp response in the sender's language.

## Tech Stack
- **API Framework:** FastAPI + Uvicorn
- **LLM & Structured Outputs:** Google GenAI SDK (`gemini-2.5-flash`) + Pydantic v2
- **Configuration:** Python-dotenv

## Quickstart

1. **Clone the repository and install dependencies:**
   ```bash
   git clone [https://github.com/bioxim/whatsapp-ai-lead-qualifier.git](https://github.bioxim/whatsapp-ai-lead-qualifier.git)
   cd whatsapp-ai-lead-qualifier
   pip install -r requirements.txt