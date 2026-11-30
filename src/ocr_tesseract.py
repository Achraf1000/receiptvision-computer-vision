"""Adaptateur minimal vers Tesseract via pytesseract."""
from __future__ import annotations

import time
from typing import Any

import cv2
import numpy as np
import pytesseract
from pytesseract import Output

from config import TESSERACT_CMD

if TESSERACT_CMD:
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD


def words_to_text(words: list[dict[str, Any]]) -> str:
    """Reconstruit le texte ligne par ligne à partir des mots (ordre de lecture de Tesseract)."""
    lines: dict[tuple[int, int, int], list[str]] = {}
    for word in words:
        key = (word["block_num"], word["par_num"], word["line_num"])
        lines.setdefault(key, []).append(word["text"])
    return "\n".join(" ".join(tokens) for tokens in lines.values())


def run_tesseract(image: np.ndarray, lang: str = "eng", psm: int = 6) -> dict[str, Any]:
    """Exécute Tesseract une seule fois et retourne le texte, les boîtes des mots et la durée OCR."""
    if image is None or image.size == 0:
        raise ValueError("Image vide : OCR impossible.")
    if image.ndim == 3 and image.shape[2] == 3:
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)  # pytesseract interprète les tableaux en RGB

    start = time.perf_counter()
    data = pytesseract.image_to_data(
        image,
        lang=lang,
        output_type=Output.DICT,
        config=f"--oem 3 --psm {psm}",
    )
    elapsed_s = time.perf_counter() - start

    words: list[dict[str, Any]] = []
    for index, token in enumerate(data.get("text", [])):
        token = str(token).strip()
        if not token:
            continue
        try:
            confidence = float(data["conf"][index])
        except (ValueError, TypeError, KeyError):
            confidence = -1.0

        words.append({
            "text": token,
            "confidence": confidence,
            "left": int(data["left"][index]),
            "top": int(data["top"][index]),
            "width": int(data["width"][index]),
            "height": int(data["height"][index]),
            "block_num": int(data["block_num"][index]),
            "par_num": int(data["par_num"][index]),
            "line_num": int(data["line_num"][index]),
        })

    return {"engine": "tesseract", "text": words_to_text(words), "words": words, "elapsed_s": elapsed_s}
