"""Utility helpers for image validation, conversion, and safe math."""

from __future__ import annotations

from pathlib import Path
from typing import Union

import cv2
import numpy as np
from PIL import Image

from src.config import SUPPORTED_IMAGE_EXTENSIONS

PathLike = Union[str, Path]


class ImageValidationError(ValueError):
    """Raised when an input image fails validation."""


def ensure_odd(value: int, name: str = "kernel") -> int:
    """Ensure a kernel size is a positive odd integer.

    Args:
        value: Candidate kernel size.
        name: Parameter name used in error messages.

    Returns:
        The validated odd positive integer.

    Raises:
        ValueError: If value is not a positive odd integer.
    """
    if value < 1 or value % 2 == 0:
        raise ValueError(f"{name} must be a positive odd integer (got {value}).")
    return value


def safe_circularity(area: float, perimeter: float) -> float:
    """Compute circularity = 4 * pi * area / perimeter^2 safely.

    Args:
        area: Contour area in pixels.
        perimeter: Contour perimeter in pixels.

    Returns:
        Circularity in [0, 1+] range, or 0.0 when perimeter is zero/invalid.
    """
    if perimeter <= 0.0 or area <= 0.0:
        return 0.0
    return float((4.0 * np.pi * area) / (perimeter * perimeter))


def validate_image_array(image: np.ndarray | None, source: str = "image") -> np.ndarray:
    """Validate that an array is a non-empty image.

    Args:
        image: Candidate image array.
        source: Label for error messages.

    Returns:
        The validated image array.

    Raises:
        ImageValidationError: If the image is None, empty, or has invalid shape.
    """
    if image is None:
        raise ImageValidationError(f"{source} is empty or could not be decoded.")

    if not isinstance(image, np.ndarray):
        raise ImageValidationError(f"{source} must be a NumPy ndarray.")

    if image.size == 0:
        raise ImageValidationError(f"{source} has zero size.")

    if image.ndim not in (2, 3):
        raise ImageValidationError(
            f"{source} must be 2D (grayscale) or 3D (color); got ndim={image.ndim}."
        )

    if image.ndim == 3 and image.shape[2] not in (1, 3, 4):
        raise ImageValidationError(
            f"{source} channel count must be 1, 3, or 4; got {image.shape[2]}."
        )

    return image


def load_image_bgr(path: PathLike) -> np.ndarray:
    """Load an image from disk as a BGR uint8 array (OpenCV convention).

    Supports JPG, JPEG, and PNG. Grayscale, RGB, and RGBA inputs are normalized
    to 3-channel BGR.

    Args:
        path: Filesystem path to the image.

    Returns:
        BGR image as uint8 ndarray with shape (H, W, 3).

    Raises:
        ImageValidationError: On unsupported format, missing file, or corrupt data.
        FileNotFoundError: If the path does not exist.
    """
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"Image file not found: {file_path}")

    suffix = file_path.suffix.lower()
    if suffix not in SUPPORTED_IMAGE_EXTENSIONS:
        raise ImageValidationError(
            f"Unsupported format '{suffix}'. Allowed: {sorted(SUPPORTED_IMAGE_EXTENSIONS)}"
        )

    # Use Pillow first for robust decoding and RGBA handling, then convert to BGR.
    try:
        with Image.open(file_path) as pil_image:
            pil_image.load()
            if pil_image.size[0] == 0 or pil_image.size[1] == 0:
                raise ImageValidationError(f"Image has invalid dimensions: {pil_image.size}")
            rgb = pil_image.convert("RGB")
            rgb_array = np.array(rgb, dtype=np.uint8)
    except ImageValidationError:
        raise
    except OSError as exc:
        raise ImageValidationError(f"Corrupt or unreadable image: {file_path}") from exc

    bgr = cv2.cvtColor(rgb_array, cv2.COLOR_RGB2BGR)
    return validate_image_array(bgr, source=str(file_path))


def load_image_from_bytes(data: bytes, filename: str = "upload") -> np.ndarray:
    """Decode image bytes (e.g. Streamlit upload) into a BGR uint8 array.

    Args:
        data: Raw file bytes.
        filename: Original filename used for extension checks and messages.

    Returns:
        BGR image as uint8 ndarray with shape (H, W, 3).

    Raises:
        ImageValidationError: On empty bytes, unsupported format, or corrupt data.
    """
    if not data:
        raise ImageValidationError("Uploaded file is empty.")

    suffix = Path(filename).suffix.lower()
    if suffix and suffix not in SUPPORTED_IMAGE_EXTENSIONS:
        raise ImageValidationError(
            f"Unsupported format '{suffix}'. Allowed: {sorted(SUPPORTED_IMAGE_EXTENSIONS)}"
        )

    buffer = np.frombuffer(data, dtype=np.uint8)
    decoded = cv2.imdecode(buffer, cv2.IMREAD_UNCHANGED)
    if decoded is None:
        raise ImageValidationError(
            f"Failed to decode image '{filename}'. File may be corrupt or empty."
        )

    return normalize_to_bgr(decoded, source=filename)


def normalize_to_bgr(image: np.ndarray, source: str = "image") -> np.ndarray:
    """Normalize grayscale / BGRA / BGR arrays to 3-channel BGR uint8.

    Args:
        image: Input image from OpenCV (BGR/BGRA/grayscale).
        source: Label for error messages.

    Returns:
        BGR uint8 image with shape (H, W, 3).
    """
    image = validate_image_array(image, source=source)

    if image.dtype != np.uint8:
        image = np.clip(image, 0, 255).astype(np.uint8)

    if image.ndim == 2:
        return cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)

    channels = image.shape[2]
    if channels == 1:
        return cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
    if channels == 3:
        return image.copy()
    if channels == 4:
        return cv2.cvtColor(image, cv2.COLOR_BGRA2BGR)

    raise ImageValidationError(f"{source} has unsupported channel count: {channels}")


def bgr_to_rgb(image: np.ndarray) -> np.ndarray:
    """Convert BGR image to RGB for display libraries such as Streamlit/Pillow."""
    image = validate_image_array(image)
    if image.ndim == 2:
        return cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
    return cv2.cvtColor(image, cv2.COLOR_BGR2RGB)


def rgb_to_bgr(image: np.ndarray) -> np.ndarray:
    """Convert RGB image to BGR for OpenCV processing."""
    image = validate_image_array(image)
    if image.ndim == 2:
        return cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
    return cv2.cvtColor(image, cv2.COLOR_RGB2BGR)


def get_image_resolution(image: np.ndarray) -> tuple[int, int]:
    """Return (width, height) of an image array."""
    image = validate_image_array(image)
    height, width = image.shape[:2]
    return width, height
