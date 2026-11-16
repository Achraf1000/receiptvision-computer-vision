"""Adaptateur minimal vers Tesseract via pytesseract."""
from __future__ import annotations

from typing import Any

import numpy as np
import pytesseract
from pytesseract import Output


def run_tesseract(image: np.ndarray, lang: str = "eng") -> dict[str, Any]:
    """Exécute Tesseract et retourne le texte ainsi que les boîtes des mots."""
    if image is None or image.size == 0:
        raise ValueError("Image vide : OCR impossible.")

    data = pytesseract.image_to_data(
        image,
        lang=lang,
        output_type=Output.DICT,
        config="--oem 3 --psm 6",
    )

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

    text = pytesseract.image_to_string(image, lang=lang, config="--oem 3 --psm 6")
    return {"engine": "tesseract", "text": text.strip(), "words": words}
