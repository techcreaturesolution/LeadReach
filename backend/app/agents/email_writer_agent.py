"""AI Email Writer Agent (SRS 9.7, Section 12).

Generates personalized outreach email content using enriched company data.
Supports: Cold, Follow-Up, Partnership, Marketing templates.
"""

import json
import logging

from app.agents.llm import llm_json, DEFAULT_MODEL

logger = logging.getLogger(__name__)

TEMPLATE_PROMPTS = {
    "cold": """Write a cold outreach email to {company_name}, a {category} company in {city}.
They offer: {services}. Website: {website}.
Goal: {goal}
Tone: {tone}
{custom_instructions}

Generate a professional cold email that references their specific business.
Do NOT fabricate personal details about individuals.""",

    "follow_up": """Write a follow-up email to {company_name} ({category}, {city}).
This is a follow-up to a previous outreach that hasn't received a response.
Services they offer: {services}. Website: {website}.
Goal: {goal}
Tone: {tone}
{custom_instructions}

Be brief, reference the initial outreach, and provide additional value.""",

    "partnership": """Write a B2B partnership proposal email to {company_name}.
Industry: {category}, Location: {city}.
Their services: {services}. Website: {website}.
Goal: {goal}
Tone: {tone}
{custom_instructions}

Propose a mutually beneficial collaboration.""",

    "marketing": """Write a marketing/promotional email to {company_name} ({category}, {city}).
Their services: {services}. Website: {website}.
Goal: {goal}
Tone: {tone}
{custom_instructions}

Highlight how our offering can help their business.""",
}


async def generate_email(
    company_data: dict,
    template_type: str = "cold",
    tone: str = "professional",
    campaign_goal: str | None = None,
    custom_instructions: str | None = None,
) -> dict:
    """Generate a personalized email for one company."""
    template = TEMPLATE_PROMPTS.get(template_type, TEMPLATE_PROMPTS["cold"])

    services_str = ", ".join(company_data.get("services", [])) if company_data.get("services") else "N/A"

    prompt = template.format(
        company_name=company_data.get("name", "the company"),
        category=company_data.get("category", ""),
        city=company_data.get("city", ""),
        services=services_str,
        website=company_data.get("website_url", "N/A"),
        goal=campaign_goal or "business outreach",
        tone=tone,
        custom_instructions=custom_instructions or "",
    )

    system_prompt = """You are an expert business email copywriter.
Return a JSON object with:
- "subject": email subject line (max 80 chars)
- "body": email body in plain text (use \\n for line breaks)

Rules:
- Never fabricate personal details not provided
- Keep it concise and actionable
- Include a clear CTA
- Add an unsubscribe notice at the bottom"""

    try:
        result = await llm_json(prompt, system_prompt=system_prompt)
        data = json.loads(result)
        return {
            "company_id": str(company_data.get("company_id", "")),
            "company_name": company_data.get("name", ""),
            "subject": data.get("subject", ""),
            "body": data.get("body", ""),
        }
    except Exception as e:
        logger.error("Email generation error for %s: %s", company_data.get("name"), e)
        return {
            "company_id": str(company_data.get("company_id", "")),
            "company_name": company_data.get("name", ""),
            "subject": "",
            "body": "",
            "error": str(e),
        }


async def generate_emails_batch(
    companies: list[dict],
    template_type: str = "cold",
    tone: str = "professional",
    campaign_goal: str | None = None,
    custom_instructions: str | None = None,
) -> list[dict]:
    """Generate personalized emails for a batch of companies."""
    results = []
    for company in companies:
        result = await generate_email(
            company,
            template_type=template_type,
            tone=tone,
            campaign_goal=campaign_goal,
            custom_instructions=custom_instructions,
        )
        results.append(result)
    return results
