"""Centralized algorithm parameters for coin detection pipeline."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class DetectionConfig:
    """Configurable parameters for the coin detection pipeline.

    Attributes:
        blur_kernel_size: Odd positive integer for Gaussian blur kernel.
        threshold_method: 'otsu' (default) or 'adaptive'.
        foreground_polarity: 'dark' (coins darker than background) or 'light'.
        adaptive_block_size: Odd block size for adaptive thresholding (>= 3).
        adaptive_c: Constant subtracted from weighted mean in adaptive threshold.
        morph_kernel_size: Odd positive integer for morphology structuring element.
        morph_iterations: Number of opening/closing iterations (>= 1).
        min_area: Minimum contour area (pixels) to accept as a coin candidate.
        max_area: Maximum contour area (pixels); 0 means no upper limit.
        min_circularity: Minimum circularity score in [0, 1].
        min_aspect_ratio: Minimum width/height ratio of bounding box.
        max_aspect_ratio: Maximum width/height ratio of bounding box.
    """

    blur_kernel_size: int = 5
    threshold_method: str = "otsu"
    foreground_polarity: str = "dark"
    adaptive_block_size: int = 11
    adaptive_c: float = 2.0
    morph_kernel_size: int = 5
    morph_iterations: int = 2
    min_area: float = 500.0
    max_area: float = 0.0
    min_circularity: float = 0.70
    min_aspect_ratio: float = 0.75
    max_aspect_ratio: float = 1.25

    def to_dict(self) -> dict[str, Any]:
        """Return configuration as a plain dictionary."""
        return asdict(self)

    def validate(self) -> list[str]:
        """Validate parameters and return a list of error messages (empty if valid)."""
        errors: list[str] = []

        if self.blur_kernel_size < 1 or self.blur_kernel_size % 2 == 0:
            errors.append(
                "blur_kernel_size must be a positive odd integer "
                f"(got {self.blur_kernel_size})."
            )

        if self.threshold_method not in {"otsu", "adaptive"}:
            errors.append(
                "threshold_method must be 'otsu' or 'adaptive' "
                f"(got '{self.threshold_method}')."
            )

        if self.foreground_polarity not in {"dark", "light"}:
            errors.append(
                "foreground_polarity must be 'dark' or 'light' "
                f"(got '{self.foreground_polarity}')."
            )

        if self.adaptive_block_size < 3 or self.adaptive_block_size % 2 == 0:
            errors.append(
                "adaptive_block_size must be an odd integer >= 3 "
                f"(got {self.adaptive_block_size})."
            )

        if self.morph_kernel_size < 1 or self.morph_kernel_size % 2 == 0:
            errors.append(
                "morph_kernel_size must be a positive odd integer "
                f"(got {self.morph_kernel_size})."
            )

        if self.morph_iterations < 1:
            errors.append(
                f"morph_iterations must be >= 1 (got {self.morph_iterations})."
            )

        if self.min_area < 0:
            errors.append(f"min_area must be >= 0 (got {self.min_area}).")

        if self.max_area < 0:
            errors.append(f"max_area must be >= 0 (got {self.max_area}).")

        if self.max_area > 0 and self.max_area < self.min_area:
            errors.append(
                "max_area must be 0 (unlimited) or >= min_area "
                f"(got min={self.min_area}, max={self.max_area})."
            )

        if not 0.0 <= self.min_circularity <= 1.0:
            errors.append(
                "min_circularity must be in [0, 1] "
                f"(got {self.min_circularity})."
            )

        if self.min_aspect_ratio <= 0 or self.max_aspect_ratio <= 0:
            errors.append("aspect ratio bounds must be positive.")

        if self.min_aspect_ratio > self.max_aspect_ratio:
            errors.append(
                "min_aspect_ratio must be <= max_aspect_ratio "
                f"(got {self.min_aspect_ratio} > {self.max_aspect_ratio})."
            )

        return errors


def default_config() -> DetectionConfig:
    """Return a fresh copy of the default detection configuration."""
    return DetectionConfig()


# Supported upload formats for the Streamlit application.
SUPPORTED_IMAGE_EXTENSIONS: frozenset[str] = frozenset({".jpg", ".jpeg", ".png"})

# Project metadata used by the UI and documentation.
PROJECT_NAME = "Automatic Coin Detection & Counter"
PROJECT_TITLE = (
    "Implementasi Pengolahan Citra Digital untuk Deteksi dan Penghitungan "
    "Jumlah Koin Secara Otomatis Menggunakan OpenCV"
)
STUDENT_NAME = "Moh Pidal Mudrika"
STUDENT_NIM = "241011400341"
UNIVERSITY = "Universitas Pamulang"
STUDY_PROGRAM = "Teknik Informatika S-1"
COURSE = "Pengolahan Citra Digital"
