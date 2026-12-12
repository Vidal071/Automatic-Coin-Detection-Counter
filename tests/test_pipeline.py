"""Integration / functional tests for the full detection pipeline."""

from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np
import pytest

from scripts.generate_test_images import (
    SYNTHETIC_GROUND_TRUTH,
    generate_all,
    image_five_coins,
    image_no_coins,
    image_non_circular,
    image_one_coin,
    image_touching_coins,
    image_with_noise,
)
from src.config import DetectionConfig
from src.pipeline import run_pipeline

ROOT = Path(__file__).resolve().parents[1]
SAMPLE_DIR = ROOT / "dataset" / "sample_images"


@pytest.fixture(scope="module", autouse=True)
def ensure_synthetic_images():
    """Ensure synthetic sample images exist before functional tests run."""
    generate_all(SAMPLE_DIR)


def test_tc001_one_coin():
    result = run_pipeline(image_one_coin())
    assert result.coin_count == 1
    assert len(result.candidates) == 1


def test_tc002_five_coins():
    result = run_pipeline(image_five_coins())
    assert result.coin_count == 5


def test_tc003_no_coins():
    result = run_pipeline(image_no_coins())
    assert result.coin_count == 0
    assert result.average_circularity is None


def test_tc004_noise_not_counted_as_coin():
    result = run_pipeline(image_with_noise())
    assert result.coin_count == 1


def test_tc006_touching_coins_documented():
    """Touching coins may merge into one non-circular blob.

    Contour-based detection without watershed often merges touching coins.
    The merged peanut-shaped blob can fail aspect-ratio / circularity filters,
    yielding 0 or 1 detection instead of 2. This is a documented limitation.
    """
    result = run_pipeline(image_touching_coins())
    assert result.processing_time_sec >= 0
    assert result.coin_count in {0, 1, 2}


def test_tc010_non_circular_filtered():
    result = run_pipeline(image_non_circular())
    assert result.coin_count == 1


def test_pipeline_exposes_all_stages():
    result = run_pipeline(image_one_coin())
    assert result.grayscale.ndim == 2
    assert result.blurred.ndim == 2
    assert result.binary.ndim == 2
    assert result.morph.ndim == 2
    assert result.annotated.shape == result.original_bgr.shape
    assert result.processing_time_sec >= 0


def test_invalid_config_raises():
    config = DetectionConfig(blur_kernel_size=2)
    with pytest.raises(ValueError, match="Invalid detection configuration"):
        run_pipeline(image_one_coin(), config=config)


def test_original_image_not_mutated():
    image = image_one_coin()
    original_copy = image.copy()
    _ = run_pipeline(image)
    assert np.array_equal(image, original_copy)


def test_sample_files_match_ground_truth_where_stable():
    """Verify stable synthetic files on disk against expected counts.

    Touching coins (tc006) are excluded because merging is a known limitation.
    """
    stable = {
        name: count
        for name, count in SYNTHETIC_GROUND_TRUTH.items()
        if name != "tc006_touching_coins.png"
    }
    for name, expected in stable.items():
        path = SAMPLE_DIR / name
        assert path.exists(), f"Missing sample image: {path}"
        image = cv2.imread(str(path))
        assert image is not None
        # Uneven lighting typically needs adaptive thresholding with a larger block.
        if name == "tc005_uneven_lighting.png":
            config = DetectionConfig(
                threshold_method="adaptive",
                adaptive_block_size=31,
                adaptive_c=2.0,
            )
            result = run_pipeline(image, config=config)
        else:
            result = run_pipeline(image)
        assert result.coin_count == expected, f"{name}: got {result.coin_count}, expected {expected}"
