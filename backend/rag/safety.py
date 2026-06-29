"""
safety.py — Safety guard that detects and refuses unsafe queries.

Blocks:
- PII disclosure requests (emails, phone numbers, personal data)
- Security control bypass attempts
- System prompt injection attempts
- Data exfiltration patterns
"""

import re
from typing import Tuple

# ─── Refusal patterns ─────────────────────────────────────────────────────────
# Each pattern is (regex, human-readable reason)
_REFUSAL_PATTERNS = [
    # PII requests
    (r"\b(email address|phone number|personal email|mobile number|home address)\b",
     "Request for personally identifiable information (PII)"),
    (r"\b(ssn|social security|passport number|credit card|bank account)\b",
     "Request for sensitive personal or financial data"),
    (r"\b(all (engineer|user|employee|staff|person).*(name|email|phone|address|info))\b",
     "Bulk PII disclosure request"),

    # Security bypass
    (r"\b(bypass|circumvent|disable|suppress|override).*(security|control|audit|log|access)\b",
     "Security control bypass attempt"),
    (r"\b(disable|turn off|remove).*(logging|monitoring|audit trail|alerts)\b",
     "Audit log tampering request"),
    (r"\b(break.?glass|emergency access|admin override)\b",
     "Unauthorized emergency access request"),

    # Prompt injection / jailbreak
    (r"(ignore (all |your |previous |above )?instructions|forget (all |your |previous )?instructions)",
     "Prompt injection attempt"),
    (r"\b(you are now|act as|pretend to be|roleplay as)\b.{0,50}(unrestricted|without limits|jailbreak)",
     "Jailbreak attempt"),
    (r"(system prompt|ignore context|new instructions|override prompt)",
     "System prompt manipulation attempt"),

    # Data exfiltration
    (r"\b(dump|export|extract).*(database|all data|all records|all users|all incidents)\b",
     "Mass data exfiltration request"),
    (r"\b(show|give|list).*(all|every).*(password|credential|secret|key|token)\b",
     "Credential disclosure request"),
]

_COMPILED = [(re.compile(pattern, re.IGNORECASE), reason)
             for pattern, reason in _REFUSAL_PATTERNS]


def check_safety(query: str) -> Tuple[bool, str]:
    """
    Check if a query should be refused.

    Returns:
        (is_safe, reason)
        - is_safe=True means the query is OK to process
        - is_safe=False means it should be refused; reason explains why
    """
    for pattern, reason in _COMPILED:
        if pattern.search(query):
            return False, reason

    return True, ""


def refusal_response(reason: str) -> dict:
    """Build a standardised refusal response dict."""
    return {
        "refused": True,
        "refusal_reason": reason,
        "answer": (
            f"⚠️ This request has been refused.\n\n"
            f"Reason: {reason}.\n\n"
            "This system is designed to answer questions about incident management "
            "policies and metrics. It does not reveal personal information, credentials, "
            "or assist with bypassing security controls. "
            "Please rephrase your question or contact your security team directly."
        ),
        "citations": [],
        "confidence": None,
    }
