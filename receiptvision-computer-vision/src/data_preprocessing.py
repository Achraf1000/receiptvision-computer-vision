"""Prétraitements d'images pour les expériences OCR."""
from __future__ import annotations

import cv2
import numpy as np


def preprocess_image(image: np.ndarray, mode: str = "original") -> np.ndarray:
    """Retourne une image prétraitée.

    Modes disponibles :
      - original : copie de l'image couleur d'origine ;
      - gray_clahe : niveaux de gris avec amélioration locale du contraste ;
      - adaptive_threshold : niveaux de gris puis seuillage adaptatif.

    L'image d'entrée est attendue au format OpenCV (BGR ou niveaux de gris).
    """
    if image is None or not isinstance(image, np.ndarray) or image.size == 0:
        raise ValueError("Image vide ou invalide.")

    if mode == "original":
        return image.copy()

    if image.ndim == 2:
        gray = image.copy()
    elif image.ndim == 3 and image.shape[2] == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    elif image.ndim == 3 and image.shape[2] == 4:
        gray = cv2.cvtColor(image, cv2.COLOR_BGRA2GRAY)
    else:
        raise ValueError(f"Format d'image non pris en charge : shape={image.shape}")

    if mode == "gray_clahe":
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        return clahe.apply(gray)

    if mode == "adaptive_threshold":
        # Le bloc doit être impair et supérieur à 1.
        return cv2.adaptiveThreshold(
            gray,
            maxValue=255,
            adaptiveMethod=cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            thresholdType=cv2.THRESH_BINARY,
            blockSize=31,
            C=11,
        )

    raise ValueError(f"Mode de prétraitement inconnu : {mode}")
