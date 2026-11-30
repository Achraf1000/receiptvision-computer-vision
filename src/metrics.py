"""Métriques de transcription OCR et d'extraction de champs.

Règles de normalisation (identiques pour toutes les méthodes) :
- texte : Unicode NFKC, majuscules (SROIE est entièrement en majuscules), espaces et retours
  à la ligne réduits à un seul espace ; la ponctuation est conservée telle quelle ;
- dates : comparées comme chaînes normalisées brutes en v0 (pas de normalisation de format) ;
- total : seuls les chiffres et le séparateur décimal sont conservés, format « 0.00 ».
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
    # shortcut: les dates sont comparées telles quelles (25/12/2018 ≠ 25-12-18) ; normaliser en ISO quand l'extraction sera améliorée.
    return value


def field_match(name: str, gold: Optional[str], pred: Optional[str]) -> bool:
    gold_n = normalize_field(name, gold)
    return gold_n is not None and gold_n == normalize_field(name, pred)
