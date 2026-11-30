import numpy as np
import cv2
import pytest

from config import TESSERACT_CMD
from ocr_tesseract import run_tesseract, words_to_text
from run_experiment import evaluate_receipt
from sroie import val_keys


def test_val_keys_deterministic_and_held_out_from_train():
    keys = [f"X{i:03d}" for i in range(100)]
    val = val_keys(keys)
    assert len(val) == 15 and val <= set(keys)
    assert val == val_keys(list(reversed(keys)))  # indépendant de l'ordre d'entrée


def test_words_to_text_groups_lines():
    words = [
        {"text": "TOTAL", "block_num": 1, "par_num": 1, "line_num": 1},
        {"text": "9.00", "block_num": 1, "par_num": 1, "line_num": 1},
        {"text": "THANK", "block_num": 1, "par_num": 1, "line_num": 2},
    ]
    assert words_to_text(words) == "TOTAL 9.00\nTHANK"


def test_ocr_failure_is_recorded_not_fatal():
    row = evaluate_receipt({"key": "BAD", "image": None, "reference": "A", "entities": {}}, "original", psm=6)
    assert row["key"] == "BAD" and "ValueError" in row["error"]


def test_empty_ocr_and_metric_errors(monkeypatch):
    import run_experiment

    monkeypatch.setattr(run_experiment, "run_tesseract", lambda image, psm: {"text": "", "elapsed_s": 0.1})
    image = np.zeros((10, 10, 3), np.uint8)
    row = evaluate_receipt({"key": "K", "image": image, "reference": "TOTAL 9.00", "entities": {"total": "9.00"}}, "original", psm=6)
    assert row["error"] == "" and row["cer"] == 1.0
    assert row["match_total"] == 0.0 and row["match_company"] is None  # pas de vérité terrain : exclu de la moyenne
    row = evaluate_receipt({"key": "E", "image": image, "reference": "", "entities": {}}, "original", psm=6)
    assert "ValueError" in row["error"]  # référence vide : consignée, le run continue


@pytest.mark.skipif(not TESSERACT_CMD, reason="Tesseract non installé")
def test_tesseract_reads_rendered_text():
    image = np.full((120, 500, 3), 255, np.uint8)
    cv2.putText(image, "TOTAL 12.50", (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 0), 3)
    result = run_tesseract(image)
    assert "TOTAL" in result["text"].upper() and "12.50" in result["text"]
    assert result["elapsed_s"] > 0
