import numpy as np
import cv2
import pytest

from config import FIELDS, TESSERACT_CMD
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

    monkeypatch.setattr(run_experiment, "run_tesseract", lambda image, psm=6: {"text": "", "elapsed_s": 0.1})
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


def test_ocr_error_is_recorded(monkeypatch):
    import pytesseract
    import run_experiment

    def boom(image, psm=6):
        raise pytesseract.TesseractError(1, "boom")

    monkeypatch.setattr(run_experiment, "run_tesseract", boom)
    image = np.zeros((10, 10, 3), np.uint8)
    row = evaluate_receipt({"key": "T", "image": image, "reference": "A", "entities": {}}, "original", psm=6)
    assert "TesseractError" in row["error"]


@pytest.mark.parametrize("argv", [["--split", "test"], ["--limit", "0"]])
def test_main_rejects_invalid_args_before_any_work(monkeypatch, argv):
    import run_experiment

    monkeypatch.setattr("sys.argv", ["run_experiment.py", *argv])
    with pytest.raises(SystemExit):
        run_experiment.main()


def test_summarize_fully_failed_mode():
    import pandas as pd
    from run_experiment import summarize

    df = pd.DataFrame([
        {"key": "A", "preprocess": "original", "error": "", "cer": 0.2, "wer": 0.4, "t_ocr_s": 1.0,
         **{f"match_{f}": 1.0 for f in FIELDS}},
        {"key": "A", "preprocess": "clahe", "error": "ValueError()"},
    ])
    summary = summarize(df)
    assert summary["clahe"]["n"] == 0 and summary["clahe"]["n_failed"] == 1 and summary["clahe"]["cer_mean"] is None
    assert summary["original"]["n"] == 1 and summary["original"]["cer_std"] is None  # n=1 : NaN -> None
