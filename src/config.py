"""Configuration centralisée du prototype ReceiptVision."""
import os
import shutil
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data"
RESULTS_DIR = ROOT_DIR / "results"

SUPPORTED_IMAGE_TYPES = ("jpg", "jpeg", "png", "bmp", "tif", "tiff")
DEFAULT_TESSERACT_LANG = "eng"
PREPROCESS_MODES = ("original", "gray_clahe", "adaptive_threshold")
FIELDS = ("company", "date", "address", "total")

# Dataset : version nettoyée de SROIE sur Hugging Face (cache local, non versionné).
# v1 : texte complet des lignes (la v0, jsdnrs/ICDAR2019-SROIE, tronquait à la première virgule).
SROIE_REPO = "rth/sroie-2019-v2"
SROIE_REVISION = "ede4bd3cd7e687bd5580d0e3f52cda1b4e9bac1c"
HF_CACHE_DIR = DATA_DIR / "raw" / "hf_cache"
SEED = 42
VAL_FRACTION = 0.15  # validation tirée du train officiel ; le test reste réservé à l'évaluation finale

# Tesseract : variable TESSERACT_CMD, sinon PATH, sinon emplacement Windows par défaut.
_WINDOWS_TESSERACT = Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe")
TESSERACT_CMD = os.environ.get("TESSERACT_CMD") or shutil.which("tesseract") or (
    str(_WINDOWS_TESSERACT) if _WINDOWS_TESSERACT.exists() else None
)
