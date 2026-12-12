"""Stage 4–5: thresholding and morphological operations for coin/background separation."""

from __future__ import annotations

import cv2
import numpy as np

from src.utils import ensure_odd, validate_image_array


def apply_threshold(
    blurred_gray: np.ndarray,
    method: str = "otsu",
    foreground_polarity: str = "dark",
    adaptive_block_size: int = 11,
    adaptive_c: float = 2.0,
) -> np.ndarray:
    """Create a binary mask that separates coin foreground from background.

    The returned mask always has white (255) foreground pixels so contour
    detection can treat coins as white objects on a black background.

    Args:
        blurred_gray: Pre-blurred grayscale image.
        method: 'otsu' for global Otsu thresholding, 'adaptive' for local.
        foreground_polarity: 'dark' if coins are darker than the background,
            'light' if coins are brighter.
        adaptive_block_size: Odd neighborhood size for adaptive thresholding.
        adaptive_c: Constant subtracted from the local mean (adaptive only).

    Returns:
        Binary uint8 mask with foreground = 255 and background = 0.
    """
    blurred_gray = validate_image_array(blurred_gray, source="threshold input")
    if blurred_gray.ndim != 2:
        raise ValueError("Thresholding expects a 2D grayscale image.")

    method = method.lower().strip()
    foreground_polarity = foreground_polarity.lower().strip()

    if method not in {"otsu", "adaptive"}:
        raise ValueError(f"Unknown threshold method: {method}")

    if foreground_polarity not in {"dark", "light"}:
        raise ValueError(f"Unknown foreground polarity: {foreground_polarity}")

    # THRESH_BINARY: pixel > T → 255; THRESH_BINARY_INV: pixel > T → 0.
    # dark coins → use INV so dark regions become white foreground.
    # light coins → use BINARY so bright regions become white foreground.
    if foreground_polarity == "dark":
        thresh_type = cv2.THRESH_BINARY_INV
    else:
        thresh_type = cv2.THRESH_BINARY

    if method == "otsu":
        _, binary = cv2.threshold(
            blurred_gray,
            0,
            255,
            thresh_type | cv2.THRESH_OTSU,
        )
    else:
        block_size = ensure_odd(adaptive_block_size, name="adaptive_block_size")
        if block_size < 3:
            raise ValueError("adaptive_block_size must be >= 3.")
        binary = cv2.adaptiveThreshold(
            blurred_gray,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            thresh_type,
            block_size,
            adaptive_c,
        )

    return binary


def apply_morphology(
    binary_mask: np.ndarray,
    kernel_size: int = 5,
    iterations: int = 2,
) -> np.ndarray:
    """Clean a binary mask with morphological opening then closing.

    Opening (erosion → dilation) removes small noise speckles.
    Closing (dilation → erosion) fills small holes and reconnects broken edges.

    Args:
        binary_mask: Binary uint8 mask (0 / 255).
        kernel_size: Odd positive structuring-element size.
        iterations: Number of times each morphology step is applied (>= 1).

    Returns:
        Cleaned binary uint8 mask.
    """
    binary_mask = validate_image_array(binary_mask, source="morphology input")
    if binary_mask.ndim != 2:
        raise ValueError("Morphology expects a 2D binary mask.")

    kernel_size = ensure_odd(kernel_size, name="morph_kernel_size")
    if iterations < 1:
        raise ValueError(f"morph_iterations must be >= 1 (got {iterations}).")

    # Elliptical element suits roughly circular coin shapes.
    structuring_element = cv2.getStructuringElement(
        cv2.MORPH_ELLIPSE,
        (kernel_size, kernel_size),
    )

    opened = cv2.morphologyEx(
        binary_mask,
        cv2.MORPH_OPEN,
        structuring_element,
        iterations=iterations,
    )
    closed = cv2.morphologyEx(
        opened,
        cv2.MORPH_CLOSE,
        structuring_element,
        iterations=iterations,
    )
    return closed
