"""Privacy and input-safety helpers for QuickBasket Support Copilot."""

import re

_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_CARD_RE = re.compile(r"(?<!\d)(?:\d{4}[-\s]?){3}\d{4}(?!\d)")
_CNIC_RE = re.compile(r"(?<!\d)\d{5}-\d{7}-\d(?!\d)")
_PHONE_RE = re.compile(
    r"(?<!\d)(?:\+92[-\s]?3\d{2}[-\s]?\d{3}[-\s]?\d{4}|03\d{2}[-\s]?\d{3}[-\s]?\d{4})(?!\d)"
)


def mask_pii(text: str) -> str:
    """Replace emails, cards, CNICs, and Pakistani mobile numbers with fixed labels."""
    if not text:
        return text

    # Apply card and CNIC patterns before phone numbers so 16-digit cards or
    # 13-digit CNICs are never partially matched as phone digits.
    masked = _EMAIL_RE.sub("[EMAIL]", text)
    masked = _CARD_RE.sub("[CARD]", masked)
    masked = _CNIC_RE.sub("[CNIC]", masked)
    masked = _PHONE_RE.sub("[PHONE]", masked)
    return masked
