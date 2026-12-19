import numpy as np
import pytest

from ocr_paddle import parse_paddle_result, to_bgr3
from ocr_tesseract import words_to_text


def test_parse_groups_segments_into_reading_order_lines():
    flat = {
        "rec_texts": ["9.00", "TOTAL", "THANK YOU", ""],
        "rec_scores": [0.91, 0.98, 0.95, 0.1],
        "rec_boxes": [[200, 52, 240, 66], [10, 50, 60, 64], [20, 90, 120, 104], [0, 0, 1, 1]],
    }
    for payload in (flat, {"res": flat}):
        words = parse_paddle_result(payload)
        assert words_to_text(words) == "TOTAL 9.00\nTHANK YOU"
        assert words[0]["left"] == 10 and words[0]["width"] == 50


def test_parse_empty():
    assert parse_paddle_result({"rec_texts": [], "rec_scores": [], "rec_boxes": []}) == []


def test_to_bgr3_converts_gray_and_bgra():
    assert to_bgr3(np.zeros((10, 20), np.uint8)).shape == (10, 20, 3)
    assert to_bgr3(np.zeros((10, 20, 4), np.uint8)).shape == (10, 20, 3)
