"""Data Enrichment Pipeline (SRS Sections 6, 9.2–9.6).

Agents: Website Analyzer, Contact Extraction, Social Media Extraction,
Data Validation, Data Cleaner.
"""

import json
import logging
import re
from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup

from app.agents.llm import llm_json
from app.utils.validators import extract_domain, normalize_phone, normalize_url, validate_email_format

logger = logging.getLogger(__name__)

# Common social media domain patterns
SOCIAL_PATTERNS = {
    "linkedin": re.compile(r"https?://(?:www\.)?linkedin\.com/(?:company|in)/[^\s\"']+", re.I),
    "facebook": re.compile(r"https?://(?:www\.)?facebook\.com/[^\s\"']+", re.I),
    "instagram": re.compile(r"https?://(?:www\.)?instagram\.com/[^\s\"']+", re.I),
    "x": re.compile(r"https?://(?:www\.)?(?:twitter|x)\.com/[^\s\"']+", re.I),
    "youtube": re.compile(r"https?://(?:www\.)?youtube\.com/(?:channel|c|@)[^\s\"']+", re.I),
}

EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
PHONE_RE = re.compile(r"(?:\+91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}")
WHATSAPP_RE = re.compile(r"wa\.me/(\d+)")


async def enrich_company(website_url: str | None, existing_data: dict | None = None) -> dict:
    """Run full enrichment pipeline on a company website."""
    enriched: dict = existing_data.copy() if existing_data else {}

    if not website_url:
        enriched["enrichment_status"] = "partial"
        return enriched

    url = normalize_url(website_url)
    if not url:
        enriched["enrichment_status"] = "partial"
        return enriched

    # Step 1: Website Analyzer Agent — fetch pages
    pages = await _fetch_website_pages(url)
    if not pages:
        enriched["enrichment_status"] = "partial"
        return enriched

    enriched["domain"] = extract_domain(url)
    enriched["website_url"] = url

    all_html = "\n".join(pages.values())

    # Step 2: Contact Extraction Agent
    contacts = _extract_contacts(all_html)
    enriched.update(contacts)

    # Step 3: Social Media Extraction Agent
    socials = _extract_social_links(all_html)
    enriched.update(socials)

    # Step 4: AI-assisted enrichment for description and services
    ai_data = await _ai_extract_metadata(url, all_html[:8000])
    enriched.update(ai_data)

    # Step 5: Data Validation Agent
    enriched = _validate_fields(enriched)

    # Step 6: Data Cleaner Agent
    enriched = _clean_fields(enriched)

    enriched["enrichment_status"] = "complete"
    return enriched


async def _fetch_website_pages(base_url: str, max_pages: int = 5) -> dict[str, str]:
    """Fetch homepage and contact/about pages respecting robots.txt."""
    pages: dict[str, str] = {}
    headers = {
        "User-Agent": "LeadReachBot/1.0 (+https://leadreach.ai/bot)",
        "Accept": "text/html",
    }

    try:
        async with httpx.AsyncClient(
            timeout=15, follow_redirects=True, headers=headers
        ) as client:
            # Check robots.txt
            robots_url = urljoin(base_url, "/robots.txt")
            try:
                robots_resp = await client.get(robots_url)
                if robots_resp.status_code == 200:
                    robots_text = robots_resp.text.lower()
                    if "disallow: /" in robots_text and "user-agent: *" in robots_text:
                        logger.info("robots.txt disallows crawling: %s", base_url)
                        return {}
            except Exception:
                pass

            # Fetch homepage
            resp = await client.get(base_url)
            if resp.status_code != 200:
                return {}
            pages["home"] = resp.text

            # Find contact/about pages
            soup = BeautifulSoup(resp.text, "lxml")
            contact_keywords = ["contact", "about", "team", "get-in-touch"]
            found_links: list[str] = []

            for a_tag in soup.find_all("a", href=True):
                href = a_tag["href"].lower()
                text = (a_tag.get_text() or "").lower()
                if any(kw in href or kw in text for kw in contact_keywords):
                    full_url = urljoin(base_url, a_tag["href"])
                    if urlparse(full_url).netloc == urlparse(base_url).netloc:
                        found_links.append(full_url)

            for link in found_links[:max_pages - 1]:
                try:
                    page_resp = await client.get(link)
                    if page_resp.status_code == 200:
                        pages[link] = page_resp.text
                except Exception:
                    continue

    except Exception as e:
        logger.error("Failed to fetch website %s: %s", base_url, e)

    return pages


def _extract_contacts(html: str) -> dict:
    """Contact Extraction Agent (SRS 9.3)."""
    result: dict = {}

    # Extract emails
    emails = list(set(EMAIL_RE.findall(html)))
    # Filter out common non-business emails
    filtered_emails = [
        e for e in emails
        if not any(
            skip in e.lower()
            for skip in ["@example.", "@sentry.", "@wixpress.", "@wordpress.", ".png", ".jpg"]
        )
    ]

    if filtered_emails:
        # Rank: info@/sales@ first, then others
        ranked = sorted(
            filtered_emails,
            key=lambda e: (
                0 if e.lower().startswith(("info@", "sales@", "contact@")) else 1
            ),
        )
        result["email_main"] = ranked[0]
        if len(ranked) > 1:
            sales_emails = [e for e in ranked[1:] if "sales" in e.lower()]
            result["email_sales"] = sales_emails[0] if sales_emails else ranked[1]
        if len(ranked) > 2:
            support_emails = [e for e in ranked[2:] if "support" in e.lower()]
            if support_emails:
                result["email_support"] = support_emails[0]

    # Extract phones
    phones = list(set(PHONE_RE.findall(html)))
    if phones:
        result["phone_primary"] = phones[0].strip()
        if len(phones) > 1:
            result["phone_secondary"] = phones[1].strip()

    # Extract WhatsApp
    whatsapp_matches = WHATSAPP_RE.findall(html)
    if whatsapp_matches:
        result["whatsapp"] = f"+{whatsapp_matches[0]}"

    return result


def _extract_social_links(html: str) -> dict:
    """Social Media Extraction Agent (SRS 9.4)."""
    result: dict = {}
    field_map = {
        "linkedin": "linkedin_url",
        "facebook": "facebook_url",
        "instagram": "instagram_url",
        "x": "x_url",
        "youtube": "youtube_url",
    }
    for platform, pattern in SOCIAL_PATTERNS.items():
        matches = pattern.findall(html)
        if matches:
            # Take the first non-share-widget link
            url = matches[0].rstrip('"/\\')
            result[field_map[platform]] = url
    return result


async def _ai_extract_metadata(url: str, html_snippet: str) -> dict:
    """Use LLM to extract business description, services, and products."""
    prompt = f"""Analyze this website content and extract business information.
Website: {url}

HTML content (truncated):
{html_snippet[:4000]}

Return JSON with:
- "description": 1-2 sentence company description
- "services": array of services offered (max 10)
- "products": array of products offered (max 10)
- "business_type": one of "Private Limited", "Proprietorship", "LLP", "Partnership", "Franchise", "Other"

Only include data you can verify from the content. Return empty arrays if not found."""

    try:
        result = await llm_json(prompt)
        data = json.loads(result)
        return {
            k: v
            for k, v in data.items()
            if k in ("description", "services", "products", "business_type") and v
        }
    except Exception as e:
        logger.error("AI metadata extraction error: %s", e)
        return {}


def _validate_fields(data: dict) -> dict:
    """Data Validation Agent (SRS 9.5)."""
    # Validate emails
    for key in ("email_main", "email_sales", "email_support"):
        if key in data and data[key] and not validate_email_format(data[key]):
            data.pop(key, None)

    # Normalize phones
    for key in ("phone_primary", "phone_secondary", "whatsapp"):
        if key in data and data[key]:
            normalized = normalize_phone(data[key])
            if normalized:
                data[key] = normalized

    # Cross-field: domain should match email domain
    domain = data.get("domain")
    email = data.get("email_main")
    if domain and email:
        email_domain = email.split("@")[-1] if "@" in email else None
        if email_domain and email_domain != domain:
            data.setdefault("field_sources", {})
            data["field_sources"]["email_domain_mismatch"] = True

    return data


def _clean_fields(data: dict) -> dict:
    """Data Cleaner Agent (SRS 9.6)."""
    # Normalize whitespace and casing for key fields
    for key in ("name", "city", "state", "area"):
        if key in data and isinstance(data[key], str):
            data[key] = " ".join(data[key].split()).strip().title()

    # Normalize URLs
    for key in ("website_url", "linkedin_url", "facebook_url", "instagram_url", "x_url", "youtube_url"):
        if key in data and data[key]:
            data[key] = normalize_url(data[key]) or data[key]

    return data
