"""Configuration centralisée du prototype ReceiptVision."""
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data"
RESULTS_DIR = ROOT_DIR / "results"

SUPPORTED_IMAGE_TYPES = ("jpg", "jpeg", "png", "bmp", "tif", "tiff")
DEFAULT_TESSERACT_LANG = "eng"
