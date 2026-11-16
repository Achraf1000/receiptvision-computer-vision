import numpy as np
import pytest

from src.data_preprocessing import preprocess_image


def test_original_returns_copy():
    image = np.zeros((80, 120, 3), dtype=np.uint8)
    output = preprocess_image(image, "original")
    assert output.shape == image.shape
    assert output is not image


def test_clahe_returns_grayscale_image():
    image = np.zeros((80, 120, 3), dtype=np.uint8)
    output = preprocess_image(image, "gray_clahe")
    assert output.shape == (80, 120)


def test_unknown_mode_raises():
    image = np.zeros((20, 20, 3), dtype=np.uint8)
    with pytest.raises(ValueError):
        preprocess_image(image, "unknown")
