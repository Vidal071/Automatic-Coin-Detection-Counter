"""End-to-end coin detection pipeline integrating all processing stages."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any

import numpy as np

from src.config import DetectionConfig, default_config
from src.counter import average_circularity, count_coins
from src.detection import CoinCandidate, detect_coins
from src.preprocessing import apply_gaussian_blur, to_grayscale
from src.segmentation import apply_morphology, apply_threshold
from src.utils import get_image_resolution, normalize_to_bgr, validate_image_array
from src.visualization import draw_detections, ensure_bgr_for_display


@dataclass
class PipelineResult:
    """Container for all intermediate and final pipeline outputs."""

    original_bgr: np.ndarray
    grayscale: np.ndarray
    blurred: np.ndarray
    binary: np.ndarray
    morph: np.ndarray
    annotated: np.ndarray
    candidates: list[CoinCandidate]
    coin_count: int
    processing_time_sec: float
    image_width: int
    image_height: int
    average_circularity: float | None
    config: DetectionConfig
    stage_descriptions: dict[str, str] = field(default_factory=dict)

    def candidates_table_rows(self) -> list[dict[str, Any]]:
        """Return detection details as a list of row dictionaries."""
        return [candidate.to_row() for candidate in self.candidates]

    def metrics(self) -> dict[str, Any]:
        """Return summary metrics for UI cards."""
        return {
            "coin_count": self.coin_count,
            "resolution": f"{self.image_width} x {self.image_height}",
            "processing_time_sec": round(self.processing_time_sec, 4),
            "average_circularity": (
                round(self.average_circularity, 4)
                if self.average_circularity is not None
                else None
            ),
        }


STAGE_DESCRIPTIONS: dict[str, str] = {
    "original": "Gambar asli yang diterima aplikasi (BGR/RGB dinormalisasi).",
    "grayscale": (
        "Konversi grayscale mengurangi kompleksitas warna sebelum segmentasi."
    ),
    "blur": (
        "Gaussian Blur meredam noise frekuensi tinggi; kernel lebih besar "
        "lebih halus tetapi detail tepi berkurang."
    ),
    "binary": (
        "Thresholding memisahkan objek koin (foreground putih) dari latar."
    ),
    "morph": (
        "Opening menghapus noise kecil; Closing menutup lubang dan tepi putus."
    ),
    "annotated": (
        "Hasil deteksi: contour/lingkaran hijau, nomor koin, dan total count."
    ),
}


def run_pipeline(
    image: np.ndarray,
    config: DetectionConfig | None = None,
) -> PipelineResult:
    """Execute the full classical image-processing coin detection pipeline.

    Pipeline order:
        1. Normalize input to BGR
        2. Grayscale conversion
        3. Gaussian blur
        4. Thresholding (Otsu or Adaptive)
        5. Morphological opening + closing
        6. Contour detection + geometric filtering
        7. Coin counting
        8. Visualization on an image copy

    Args:
        image: Input image (BGR, RGB-like ndarray, grayscale, or BGRA).
        config: Detection parameters; defaults are used when None.

    Returns:
        PipelineResult with intermediate images, candidates, and metrics.

    Raises:
        ValueError: If configuration parameters are invalid.
        ImageValidationError: If the input image is empty or invalid.
    """
    config = config or default_config()
    errors = config.validate()
    if errors:
        raise ValueError("Invalid detection configuration:\n- " + "\n- ".join(errors))

    start = time.perf_counter()

    original_bgr = normalize_to_bgr(validate_image_array(image, source="pipeline input"))
    width, height = get_image_resolution(original_bgr)

    grayscale = to_grayscale(original_bgr)
    blurred = apply_gaussian_blur(grayscale, kernel_size=config.blur_kernel_size)
    binary = apply_threshold(
        blurred,
        method=config.threshold_method,
        foreground_polarity=config.foreground_polarity,
        adaptive_block_size=config.adaptive_block_size,
        adaptive_c=config.adaptive_c,
    )
    morph = apply_morphology(
        binary,
        kernel_size=config.morph_kernel_size,
        iterations=config.morph_iterations,
    )
    candidates = detect_coins(
        morph,
        min_area=config.min_area,
        max_area=config.max_area,
        min_circularity=config.min_circularity,
        min_aspect_ratio=config.min_aspect_ratio,
        max_aspect_ratio=config.max_aspect_ratio,
    )
    coin_count = count_coins(candidates)
    avg_circ = average_circularity(candidates)
    annotated = draw_detections(original_bgr, candidates)

    elapsed = time.perf_counter() - start

    return PipelineResult(
        original_bgr=original_bgr,
        grayscale=grayscale,
        blurred=blurred,
        binary=binary,
        morph=morph,
        annotated=annotated,
        candidates=candidates,
        coin_count=coin_count,
        processing_time_sec=elapsed,
        image_width=width,
        image_height=height,
        average_circularity=avg_circ,
        config=config,
        stage_descriptions=dict(STAGE_DESCRIPTIONS),
    )


def stage_images_for_display(result: PipelineResult) -> dict[str, np.ndarray]:
    """Return pipeline stage images converted to BGR for UI display."""
    return {
        "original": ensure_bgr_for_display(result.original_bgr),
        "grayscale": ensure_bgr_for_display(result.grayscale),
        "blur": ensure_bgr_for_display(result.blurred),
        "binary": ensure_bgr_for_display(result.binary),
        "morph": ensure_bgr_for_display(result.morph),
        "annotated": ensure_bgr_for_display(result.annotated),
    }
