"""Stage 1–3: image acquisition helpers, grayscale conversion, and Gaussian blur."""

from __future__ import annotations

import cv2
import numpy as np

from src.utils import ensure_odd, validate_image_array


def to_grayscale(image_bgr: np.ndarray) -> np.ndarray:
    """Convert a BGR image to a single-channel grayscale image.

    Grayscale reduces color complexity so subsequent segmentation focuses on
    intensity differences between coins and background.

    Args:
        image_bgr: Input image in BGR format (H, W, 3) or already grayscale.

    Returns:
        Grayscale uint8 image with shape (H, W).
    """
    image_bgr = validate_image_array(image_bgr, source="to_grayscale input")

    if image_bgr.ndim == 2:
        return image_bgr.copy()

    if image_bgr.shape[2] == 1:
        return image_bgr[:, :, 0].copy()

    return cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY)


def apply_gaussian_blur(gray_image: np.ndarray, kernel_size: int = 5) -> np.ndarray:
    """Apply Gaussian blur to reduce high-frequency noise before thresholding.

    Larger odd kernels smooth more aggressively: noise decreases, but fine
    object edges become softer and closely spaced coins may merge.

    Args:
        gray_image: Single-channel grayscale image.
        kernel_size: Positive odd kernel size (e.g. 3, 5, 7, 9).

    Returns:
        Blurred grayscale uint8 image.
    """
    gray_image = validate_image_array(gray_image, source="gaussian blur input")
    if gray_image.ndim != 2:
        raise ValueError("Gaussian blur expects a 2D grayscale image.")

    kernel_size = ensure_odd(kernel_size, name="blur_kernel_size")
    return cv2.GaussianBlur(gray_image, (kernel_size, kernel_size), sigmaX=0)
