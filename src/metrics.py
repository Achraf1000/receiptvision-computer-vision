"""Métriques de transcription OCR et d'extraction de champs.

Règles de normalisation (identiques pour toutes les méthodes) :
- texte : Unicode NFKC, majuscules (SROIE est entièrement en majuscules), espaces et retours
  à la ligne réduits à un seul espace ; la ponctuation est conservée telle quelle ;
- date : convertie en AAAA-MM-JJ si elle se lit JJ/MM/AA(AA), JJ-MM-AA(AA), JJ.MM.AA(AA), JJ MOI AA(AA)
  ou AAAA-MM-JJ (année à 2 chiffres -> 20AA) ; sinon gardée telle quelle ;
- total : seuls les chiffres et le séparateur décimal sont conservés, format « 0.00 » ;
- company, address : seuls lettres et chiffres sont comparés. Le découpage en lignes change l'espacement
  et les annotations SROIE elles-mêmes alternent « . » et « , » (« JALAN SR 1/9. » contre « 1/9, ») :
  on évalue le repérage du champ, pas sa ponctuation.
"""
from __future__ import annotations

import re
import unicodedata
from typing import Optional

from jiwer import cer, wer


def normalize_text(text: Optional[str]) -> str:
    return " ".join(unicodedata.normalize("NFKC", text or "").upper().split())


def text_metrics(reference: str, hypothesis: str) -> dict[str, float]:
    """CER et WER après normalisation. Le CER peut dépasser 1 (insertions)."""
    reference = normalize_text(reference)
    hypothesis = normalize_text(hypothesis)
    if not reference:
        raise ValueError("La référence ne peut pas être vide pour calculer CER/WER.")
    if not hypothesis:  # aucun texte reconnu : tout est à supprimer
        return {"cer": 1.0, "wer": 1.0}
    return {
        "cer": float(cer(reference, hypothesis)),
        "wer": float(wer(reference, hypothesis)),
    }


def normalize_field(name: str, value: Optional[str]) -> Optional[str]:
    """Normalise un champ avant comparaison exact-match."""
    value = normalize_text(value)
    if not value:
        return None
    if name == "total":
        digits = re.sub(r"[^\d.,]", "", value)
        digits = re.sub(r",(\d{2})$", r".\1", digits).replace(",", "")  # 9,00 -> 9.00 ; 1,234.50 -> 1234.50
        try:
            return f"{float(digits):.2f}"
        except ValueError:
            return value
    if name == "date":
        return _iso_date(value) or value
    if name in ("company", "address"):
        return re.sub(r"[^0-9A-Z]", "", value) or None
    return value


MONTHS = {m: i for i, m in enumerate(("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"), 1)}
_DMY = re.compile(r"^(\d{1,2})[/.\-](\d{1,2})[/.\-](\d{2}|\d{4})$")
_YMD = re.compile(r"^(\d{4})[/.\-](\d{1,2})[/.\-](\d{1,2})$")
_DMONY = re.compile(r"^(\d{1,2})[\s/\-]*([A-Z]{3})[A-Z]*[\s/\-]*(\d{2}|\d{4})$")


def _iso_date(value: str) -> Optional[str]:
    if m := _YMD.match(value):
        y, mo, d = int(m[1]), int(m[2]), int(m[3])
    elif m := _DMY.match(value):
        d, mo, y = int(m[1]), int(m[2]), int(m[3])
    elif (m := _DMONY.match(value)) and m[2] in MONTHS:
        d, mo, y = int(m[1]), MONTHS[m[2]], int(m[3])
    else:
        return None
    y += 2000 if y < 100 else 0
    return f"{y:04d}-{mo:02d}-{d:02d}" if 1 <= mo <= 12 and 1 <= d <= 31 else None


def field_match(name: str, gold: Optional[str], pred: Optional[str]) -> bool:
    gold_n = normalize_field(name, gold)
    return gold_n is not None and gold_n == normalize_field(name, pred)
