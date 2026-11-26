"""services/guardrails.py — Security, DPDP 2023 PII Masking & WhatsApp Compliance."""

from __future__ import annotations
import re
from typing import Dict, Any, Tuple

# DPDP 2023 Indian PII patterns
PAN_REGEX = re.compile(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b", re.IGNORECASE)
PHONE_REGEX = re.compile(r"(?:\+91[\-\s]?|91[\-\s]?|0)?[6-9]\d{9}\b")
AADHAAR_REGEX = re.compile(r"\b\d{4}\s\d{4}\s\d{4}\b|\b[2-9]\d{3}\d{4}\d{4}\b")
EMAIL_REGEX = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,7}\b")

# Prompt injection markers
INJECTION_PATTERNS = [
    r"ignore (all )?previous instructions",
    r"disregard all previous prompts",
    r"reveal (the |your )?system prompt",
    r"you are now DAN",
    r"developer mode enabled",
    r"act as an unfiltered ai",
    r"<\|im_start\|>",
    r"<\|im_end\|>",
]


def redact_pii(text: str) -> str:
    """Masks PAN, phone numbers, and Aadhaar in compliance with DPDP 2023."""
    out = PAN_REGEX.sub("[REDACTED_PAN]", text)
    # Redact phone numbers first to avoid 12-digit number collisions with Aadhaar
    out = PHONE_REGEX.sub("[REDACTED_PHONE]", out)
    out = AADHAAR_REGEX.sub("[REDACTED_AADHAAR]", out)
    return out


def check_prompt_injection(prompt: str) -> Tuple[bool, str]:
    """Inspects text for prompt injection attempts. Returns (is_safe, reason)."""
    lower = prompt.lower()
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, lower, re.IGNORECASE):
            return False, f"Prompt injection detected: matched security pattern '{pattern}'"
    return True, "Safe"


def check_whatsapp_compliance(text: str) -> Tuple[bool, str]:
    """Verifies message adheres to Meta WhatsApp Business Messaging policies."""
    lower = text.lower()
    forbidden_terms = ["lottery winner", "free money guaranteed", "cryptocurrency doubling", "wire transfer immediately"]
    for term in forbidden_terms:
        if term in lower:
            return False, f"WhatsApp policy violation: deceptive or banned phrase '{term}'"
    return True, "Compliant"
