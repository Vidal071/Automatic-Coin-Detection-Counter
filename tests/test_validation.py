"""Tests for image validation, config validation, and error handling."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from src.config import DetectionConfig
from src.utils import ImageValidationError, load_image_bgr, load_image_from_bytes, validate_image_array


def test_validate_none_image():
    with pytest.raises(ImageValidationError, match="empty"):
        validate_image_array(None)


def test_validate_empty_array():
    with pytest.raises(ImageValidationError, match="zero size"):
        validate_image_array(np.array([], dtype=np.uint8))


def test_load_missing_file(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        load_image_bgr(tmp_path / "missing.png")


def test_load_unsupported_extension(tmp_path: Path):
    path = tmp_path / "file.bmp"
    path.write_bytes(b"not-an-image")
    with pytest.raises(ImageValidationError, match="Unsupported format"):
        load_image_bgr(path)


def test_load_corrupt_bytes():
    with pytest.raises(ImageValidationError):
        load_image_from_bytes(b"not-a-real-image", filename="broken.png")


def test_empty_upload_bytes():
    with pytest.raises(ImageValidationError, match="empty"):
        load_image_from_bytes(b"", filename="empty.png")


def test_config_rejects_even_blur_kernel():
    config = DetectionConfig(blur_kernel_size=4)
    errors = config.validate()
    assert any("blur_kernel_size" in message for message in errors)


def test_config_default_is_valid():
    assert DetectionConfig().validate() == []
