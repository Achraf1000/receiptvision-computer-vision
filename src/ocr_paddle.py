"""Adaptateur PaddleOCR 3.x (PP-OCRv5 mobile, CPU), au même format de sortie que run_tesseract.

Les noms de modèles sont fixés explicitement pour que les résultats soient reproductibles
(sinon PaddleOCR prend le modèle par défaut de la version installée).
"""
from __future__ import annotations

import time
from functools import lru_cache
from typing import Any

import cv2
import numpy as np

from ocr_tesseract import words_to_text

DET_MODEL = "PP-OCRv5_mobile_det"
REC_MODEL = "en_PP-OCRv5_mobile_rec"


def to_bgr3(image: np.ndarray) -> np.ndarray:
    """PaddleOCR attend 3 canaux : les sorties CLAHE / seuillage (2D) et le BGRA sont convertis."""
    if image.ndim == 2:
        return cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
    if image.shape[2] == 4:
        return cv2.cvtColor(image, cv2.COLOR_BGRA2BGR)
    return image


def parse_paddle_result(payload: dict) -> list[dict[str, Any]]:
    """Segments détectés -> « mots » regroupés en lignes horizontales, triés en ordre de lecture.

    Accepte {"res": {...}} comme {...} ; utilise rec_texts, rec_scores et rec_boxes (x0, y0, x1, y1).
    Deux segments sont sur la même ligne si leurs centres verticaux sont à moins d'une demi-hauteur.
    """
    res = payload.get("res", payload)
    segments = [
        {"text": str(t).strip(), "confidence": float(s) * 100, "box": [int(v) for v in b]}
        for t, s, b in zip(res.get("rec_texts", []), res.get("rec_scores", []), res.get("rec_boxes", []))
        if str(t).strip()
    ]
    segments.sort(key=lambda seg: (seg["box"][1] + seg["box"][3]) / 2)
    rows: list[list[dict]] = []
    for seg in segments:
        center = (seg["box"][1] + seg["box"][3]) / 2
        height = seg["box"][3] - seg["box"][1]
        if rows:
            last = rows[-1][-1]["box"]
            if abs(center - (last[1] + last[3]) / 2) < max(height, last[3] - last[1]) / 2:
                rows[-1].append(seg)
                continue
        rows.append([seg])

    words = []
    for line_num, row in enumerate(rows, start=1):
        for seg in sorted(row, key=lambda s: s["box"][0]):
            x0, y0, x1, y1 = seg["box"]
            words.append({
                "text": seg["text"], "confidence": seg["confidence"],
                "left": x0, "top": y0, "width": x1 - x0, "height": y1 - y0,
                "block_num": 1, "par_num": 1, "line_num": line_num,
            })
    return words


@lru_cache(maxsize=1)
def _engine(device: str = "cpu"):
    from paddleocr import PaddleOCR  # import paresseux : dépendance facultative et lourde

    return PaddleOCR(
        text_detection_model_name=DET_MODEL,
        text_recognition_model_name=REC_MODEL,
        use_doc_orientation_classify=False,
        use_doc_unwarping=False,
        use_textline_orientation=False,
        device=device,
    )


def paddle_version() -> str:
    from importlib.metadata import version

    return f"paddleocr {version('paddleocr')} / paddlepaddle {version('paddlepaddle')} / {DET_MODEL} + {REC_MODEL}"


def run_paddle(image: np.ndarray) -> dict[str, Any]:
    """Détection + reconnaissance PaddleOCR ; le chargement des modèles n'est pas compté dans la durée."""
    if image is None or image.size == 0:
        raise ValueError("Image vide : OCR impossible.")
    engine = _engine()
    start = time.perf_counter()
    results = engine.predict(to_bgr3(image))
    elapsed_s = time.perf_counter() - start
    words = parse_paddle_result(results[0].json) if results else []
    return {"engine": "paddleocr", "text": words_to_text(words), "words": words, "elapsed_s": elapsed_s}
