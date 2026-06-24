import re
from urllib.parse import urlparse

import phonenumbers


def normalize_phone(phone: str, default_region: str = "IN") -> str | None:
    """Normalize a phone number to E.164 format."""
    if not phone:
        return None
    try:
        parsed = phonenumbers.parse(phone, default_region)
        if phonenumbers.is_valid_number(parsed):
            return phonenumbers.format_number(
                parsed, phonenumbers.PhoneNumberFormat.E164
            )
    except phonenumbers.NumberParseException:
        pass
    return None


def validate_email_format(email: str) -> bool:
    """Basic email format validation."""
    if not email:
        return False
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email))


def extract_domain(url: str) -> str | None:
    """Extract domain from a URL."""
    if not url:
        return None
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    try:
        parsed = urlparse(url)
        domain = parsed.netloc or parsed.path.split("/")[0]
        return domain.lower().removeprefix("www.")
    except Exception:
        return None


def normalize_url(url: str) -> str | None:
    """Ensure URL has a scheme."""
    if not url:
        return None
    url = url.strip()
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    return url
