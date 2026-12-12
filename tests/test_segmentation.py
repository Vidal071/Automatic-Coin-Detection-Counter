"""Unit tests for thresholding and morphological operations."""

from __future__ import annotations

import numpy as np
import pytest

from src.segmentation import apply_morphology, apply_threshold


def _dark_coin_on_bright_bg() -> np.ndarray:
    image = np.full((120, 120), 200, dtype=np.uint8)
    image[40:80, 40:80] = 40
    return image


def test_otsu_dark_foreground_white_mask():
    gray = _dark_coin_on_bright_bg()
    binary = apply_threshold(gray, method="otsu", foreground_polarity="dark")
    assert binary.dtype == np.uint8
    assert set(np.unique(binary)).issubset({0, 255})
    # Center of the dark square should be foreground (white).
    assert binary[60, 60] == 255
    # Corner background should be black.
    assert binary[5, 5] == 0


def test_adaptive_threshold_runs():
    gray = _dark_coin_on_bright_bg()
    binary = apply_threshold(
        gray,
        method="adaptive",
        foreground_polarity="dark",
        adaptive_block_size=11,
        adaptive_c=2.0,
    )
    assert binary.shape == gray.shape


def test_invalid_threshold_method():
    gray = _dark_coin_on_bright_bg()
    with pytest.raises(ValueError, match="Unknown threshold method"):
        apply_threshold(gray, method="magic")


def test_morphology_reduces_small_noise():
    mask = np.zeros((100, 100), dtype=np.uint8)
    mask[30:70, 30:70] = 255
    mask[10, 10] = 255  # single-pixel noise
    cleaned = apply_morphology(mask, kernel_size=3, iterations=1)
    assert cleaned[50, 50] == 255
    assert cleaned[10, 10] == 0


def test_morphology_invalid_iterations():
    mask = np.zeros((20, 20), dtype=np.uint8)
    with pytest.raises(ValueError, match="morph_iterations"):
        apply_morphology(mask, kernel_size=3, iterations=0)
