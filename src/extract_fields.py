"""Extraction heuristique initiale des champs d'un ticket.

Ces règles constituent une baseline explicable, pas un modèle final.
Elles devront être évaluées et adaptées à partir des annotations SROIE.
"""
from __future__ import annotations

import re
from typing import Optional

DATE_PATTERNS = [
    re.compile(r"\b(?:0?[1-9]|[12][0-9]|3[01])[-/.](?:0?[1-9]|1[0-2])[-/.](?:\d{2}|\d{4})\b"),
    re.compile(r"\b\d{4}[-/.](?:0?[1-9]|1[0-2])[-/.](?:0?[1-9]|[12][0-9]|3[01])\b"),
]
AMOUNT_RE = re.compile(r"(?:\d{1,3}(?:,\d{3})+|\d+)(?:[.,]\d{2})")
TOTAL_KEYWORDS = ("grand total", "total due", "amount due", "net total", "total")


def _find_date(lines: list[str]) -> Optional[str]:
    for line in lines:
        for pattern in DATE_PATTERNS:
            match = pattern.search(line)
            if match:
                return match.group(0)
    return None


def extract_key_fields(text: str) -> dict[str, Optional[str]]:
    """Propose des champs à partir du texte OCR, avec règles simples."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    company = lines[0] if lines else None
    date = _find_date(lines)

    total = None
    for line in reversed(lines):
        lower = line.lower()
        if any(keyword in lower for keyword in TOTAL_KEYWORDS):
            amounts = AMOUNT_RE.findall(line)
            if amounts:
                total = amounts[-1]
                break

    # L'adresse est volontairement laissée à None dans cette première baseline :
    # son extraction nécessite une méthode mieux définie et une évaluation dédiée.
    return {
        "company": company,
        "date": date,
        "address": None,
        "total": total,
    }
