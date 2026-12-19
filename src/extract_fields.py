"""Extraction des champs d'un ticket par règles explicables (baseline sans apprentissage).

Les règles ont été réglées uniquement sur la partition de validation ; elles s'appliquent à du texte
OCR ligne par ligne (ou au texte de référence, pour isoler les erreurs d'extraction de celles de l'OCR).
"""
from __future__ import annotations

import re
from typing import Optional

from metrics import normalize_field

MONTH = r"(?:JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)[A-Z]*"
DATE_PATTERNS = [
    re.compile(r"\b(?:0?[1-9]|[12][0-9]|3[01])[-/.](?:0?[1-9]|1[0-2])[-/.](?:\d{4}|\d{2})\b"),
    re.compile(r"\b\d{4}[-/.](?:0?[1-9]|1[0-2])[-/.](?:0?[1-9]|[12][0-9]|3[01])\b"),
    re.compile(rf"\b(?:0?[1-9]|[12][0-9]|3[01])[\s/-]*{MONTH}[\s/-]*(?:\d{{4}}|\d{{2}})\b"),
]
AMOUNT_RE = re.compile(r"(?:\d{1,3}(?:,\d{3})+|\d+)[.,]\d{2}(?!\d)")
ONLY_AMOUNT_RE = re.compile(r"^(?:RM|\$)?\s*:?\s*((?:\d{1,3}(?:,\d{3})+|\d+)[.,]\d{2})$")
# Mots-clés du total, du plus fiable au moins fiable.
TOTAL_LEVELS = [
    re.compile(p)
    for p in (r"ROUNDED\s*TOTAL|TOTAL\s*ROUNDED", r"GRAND\s*TOTAL", r"TOTAL\s*AMOUNT|AMOUNT\s*DUE|TOTAL\s*DUE|PAYABLE", r"NETT?\s*TOTAL", r"TOTAL")
]
TOTAL_EXCLUDE = re.compile(
    r"SUB\s*-?\s*TOTAL|TOTAL\s*\(?\s*(?:QTY|QUANTITY|QUANTUTY|ITEM|DISC|SAVING|GST|TAX)|EXCL|INCLUDED IN|TENDER|CHANGE|^GST"
)

COMPANY_HINT = re.compile(r"(?<![A-Z])(?:SDN|BHD|S/B|ENTERPRISE|TRADING|RESTAURANT|RESTORAN|STATIONERY|HARDWARE|MART|STORE|PLT|LTD)(?![A-Z])")
# Ligne qui ne porte que la fin d'un nom coupé en deux : « CO. (M) SDN BHD », « SDN. BHD. »...
COMPANY_TAIL = re.compile(r"^(?:CO\.?\s|\(M\)|SDN|BHD|S/B|RESTAURANT|ENTERPRISE|TRADING|HOLDINGS)")
REGISTRATION = re.compile(r"\s*\((?:[A-Z .]*:\s*)?[A-Z]{0,3}\d{4,}[-\s]?[A-Z]?\)\s*$")
OWNER_PREFIX = re.compile(r"^(?:OWN(?:ED)?|OPERATED)\s+BY\s*:?\s*")
NOT_COMPANY = re.compile(r"TAX|INVOICE|RECEIPT|WELCOME|THANK|CASHIER|TEL|GST")
REGISTRATION_LINE = re.compile(r"^\(.*\)$|^[A-Z]{0,3}\d{5,}-[A-Z]$|(?<![A-Z])(?:REG|ROC)(?![A-Z])|CO\.?\s*NO|COMPANY\s*NO")
ADDRESS_STOP = re.compile(r"^(?:TEL|PHONE|FAX|GST|INVOICE|TAX|RECEIPT|DOC|DATE|CASHIER|OPEN|BUSINESS)")
ADDRESS_SKIP = re.compile(r"^(?:WWW|HTTP|EMAIL|E-MAIL)")
ADDRESS_HINT = re.compile(r"(?<![A-Z])(?:JALAN|JLN|TAMAN|LOT|NO\.|KUALA LUMPUR|SELANGOR|JOHOR|PERSIARAN|LORONG|BANDAR)(?![A-Z])")
POSTCODE = re.compile(r"(?<!LOT )(?<!\d)\d{5}(?!\d)")  # « LOT 37636 » n'est pas un code postal


def _find_date(lines: list[str]) -> Optional[str]:
    for line in lines:
        for pattern in DATE_PATTERNS:
            if match := pattern.search(line):
                return match.group(0)
    return None


def _find_company(lines: list[str]) -> tuple[Optional[str], int]:
    """Nom du commerçant et indice de sa dernière ligne (-1 si non trouvé)."""
    head = lines[:8]
    idx = next((i for i, line in enumerate(head) if COMPANY_HINT.search(line)), None)
    if idx is None:  # pas d'indice : première ligne qui ressemble à un nom
        idx = next(
            (i for i, line in enumerate(head) if sum(c.isalpha() for c in line) >= 3 and not _find_date([line]) and not NOT_COMPANY.search(line)),
            None,
        )
        if idx is None:
            return None, -1
    name = lines[idx]
    if idx > 0 and COMPANY_TAIL.match(name) and not COMPANY_HINT.search(lines[idx - 1]):
        name = f"{lines[idx - 1]} {name}"
    return OWNER_PREFIX.sub("", REGISTRATION.sub("", name)).strip() or None, idx


def _find_address(lines: list[str], start: int) -> Optional[str]:
    block, postcode_seen = [], False
    for line in lines[start + 1 : start + 9]:
        if ADDRESS_STOP.match(line.lstrip(" |:;.-_*")):  # l'OCR ajoute parfois « | » en début de ligne
            break
        if _find_date([line]):
            if block:
                break
            continue  # date imprimée juste sous le nom du commerçant
        if REGISTRATION_LINE.search(line) or ADDRESS_SKIP.match(line):
            continue
        if postcode_seen:  # après le code postal, on n'accepte qu'un nom d'État (sans chiffre)
            if not any(c.isdigit() for c in line) and len(line.split()) <= 4:
                block.append(line)
            break
        block.append(line)
        postcode_seen = bool(POSTCODE.search(line))
    text = " ".join(block)
    return text if block and (POSTCODE.search(text) or ADDRESS_HINT.search(text)) else None


def _amounts(lines: list[str], i: int) -> list[str]:
    """Montants de la ligne i, ou de la ligne suivante si elle ne contient qu'un montant."""
    if found := AMOUNT_RE.findall(lines[i]):
        return found
    if i + 1 < len(lines) and (match := ONLY_AMOUNT_RE.match(lines[i + 1])):
        return [match.group(1)]
    return []


def _find_total(lines: list[str]) -> Optional[str]:
    """Au niveau de mot-clé le plus fiable présent, le plus grand montant.

    Le plus grand montant écarte la TVA et les tableaux récapitulatifs GST du bas de ticket
    (« TOTAL 16.71 0.99 »). À défaut de ligne TOTAL, on se rabat sur le sous-total.
    """
    candidates: list[tuple[int, str]] = []
    for i, line in enumerate(lines):
        level = next((n for n, pattern in enumerate(TOTAL_LEVELS) if pattern.search(line)), None)
        if level is not None and not TOTAL_EXCLUDE.search(line):
            candidates += [(level, a) for a in _amounts(lines, i)]
    if not candidates:
        candidates = [(0, a) for i, line in enumerate(lines) if re.search(r"SUB\s*-?\s*TOTAL", line) for a in _amounts(lines, i)]
    if not candidates:
        return None
    best = min(level for level, _ in candidates)
    return max((a for level, a in candidates if level == best), key=lambda a: float(normalize_field("total", a)))


def extract_key_fields(text: str) -> dict[str, Optional[str]]:
    """Propose company, date, address et total à partir du texte (None = non trouvé)."""
    lines = [" ".join(line.upper().split()) for line in (text or "").splitlines() if line.strip()]
    company, company_idx = _find_company(lines)
    return {
        "company": company,
        "date": _find_date(lines),
        "address": _find_address(lines, company_idx) if company else None,
        "total": _find_total(lines),
    }
