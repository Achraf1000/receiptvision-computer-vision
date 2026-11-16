"""Métriques de transcription OCR."""
from __future__ import annotations

from jiwer import cer, wer


def text_metrics(reference: str, hypothesis: str) -> dict[str, float]:
    """Calcule CER et WER après normalisation minimale des espaces."""
    reference = " ".join((reference or "").split())
    hypothesis = " ".join((hypothesis or "").split())
    if not reference:
        raise ValueError("La référence ne peut pas être vide pour calculer CER/WER.")
    return {
        "cer": float(cer(reference, hypothesis)),
        "wer": float(wer(reference, hypothesis)),
    }
