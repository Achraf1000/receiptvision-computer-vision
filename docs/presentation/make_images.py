"""Illustrations de la présentation : ticket annoté (lignes Tesseract) et 3 prétraitements côte à côte."""
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(r"C:\IRM\computer vision")
sys.path.insert(0, str(ROOT / "src"))
from data_preprocessing import preprocess_image  # noqa: E402
from extract_fields import extract_key_fields  # noqa: E402
from ocr_tesseract import run_tesseract  # noqa: E402
from sroie import iter_sroie  # noqa: E402

KEY = sys.argv[1]
OUT = Path(__file__).parent

receipt = next(r for r in iter_sroie("val") if r["key"] == KEY)
image = receipt["image"]
result = run_tesseract(image)

# Boîte de ligne = union des boîtes des mots d'une même ligne Tesseract.
lines = {}
for w in result["words"]:
    k = (w["block_num"], w["par_num"], w["line_num"])
    x0, y0, x1, y1 = w["left"], w["top"], w["left"] + w["width"], w["top"] + w["height"]
    a = lines.get(k, (x0, y0, x1, y1))
    lines[k] = (min(a[0], x0), min(a[1], y0), max(a[2], x1), max(a[3], y1))
annotated = image.copy()
thick = max(2, image.shape[1] // 300)
for x0, y0, x1, y1 in lines.values():
    cv2.rectangle(annotated, (x0, y0), (x1, y1), (60, 150, 30), thick)

def resize_w(img, width):
    return cv2.resize(img, (width, int(img.shape[0] * width / img.shape[1])), interpolation=cv2.INTER_AREA)

cv2.imwrite(str(OUT / "receipt_annotated.png"), resize_w(annotated, 700))

# Bandeau des 3 prétraitements sur le haut du ticket.
top = image[int(image.shape[0] * 0.19): int(image.shape[0] * 0.4175)]
tiles = []
for mode in ("original", "gray_clahe", "adaptive_threshold"):
    p = preprocess_image(top, mode)
    p = cv2.cvtColor(p, cv2.COLOR_GRAY2BGR) if p.ndim == 2 else p
    tiles.append(resize_w(p, 520))
gap = np.full((tiles[0].shape[0], 24, 3), 255, np.uint8)
cv2.imwrite(str(OUT / "preprocessing_strip.png"), np.hstack([tiles[0], gap, tiles[1], gap, tiles[2]]))

print("shape", image.shape, "lines", len(lines), "ocr_s", round(result["elapsed_s"], 2))
print("fields", extract_key_fields(result["text"]))
print("gold", receipt["entities"])
