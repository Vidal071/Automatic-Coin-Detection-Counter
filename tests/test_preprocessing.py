"""Unit tests for grayscale conversion and Gaussian blur."""

from __future__ import annotations

import numpy as np
import pytest

from src.preprocessing import apply_gaussian_blur, to_grayscale


def test_to_grayscale_from_bgr_shape():
    image = np.zeros((40, 50, 3), dtype=np.uint8)
    image[:, :] = (10, 20, 30)
    gray = to_grayscale(image)
    assert gray.shape == (40, 50)
    assert gray.dtype == np.uint8


def test_to_grayscale_idempotent_on_gray():
    gray_in = np.arange(100, dtype=np.uint8).reshape(10, 10)
    gray_out = to_grayscale(gray_in)
    assert np.array_equal(gray_in, gray_out)


def test_gaussian_blur_requires_odd_kernel():
    gray = np.zeros((32, 32), dtype=np.uint8)
    with pytest.raises(ValueError, match="odd"):
        apply_gaussian_blur(gray, kernel_size=4)


def test_gaussian_blur_output_shape():
    gray = np.random.default_rng(0).integers(0, 255, size=(64, 64), dtype=np.uint8)
    blurred = apply_gaussian_blur(gray, kernel_size=5)
    assert blurred.shape == gray.shape
