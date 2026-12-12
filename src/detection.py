"""Stage 6: contour detection and geometric filtering of coin candidates."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

import cv2
import numpy as np

from src.utils import safe_circularity, validate_image_array


@dataclass
class CoinCandidate:
    """A contour that passed geometric validation as a coin."""

    coin_id: int
    center_x: float
    center_y: float
    area: float
    perimeter: float
    circularity: float
    bbox_x: int
    bbox_y: int
    bbox_width: int
    bbox_height: int
    enclosing_radius: float
    contour: np.ndarray

    def to_row(self) -> dict[str, Any]:
        """Return tabular fields suitable for a DataFrame (without raw contour)."""
        return {
            "Coin ID": self.coin_id,
            "Area": round(self.area, 2),
            "Perimeter": round(self.perimeter, 2),
            "Circularity": round(self.circularity, 4),
            "Center X": round(self.center_x, 2),
            "Center Y": round(self.center_y, 2),
            "BBox X": self.bbox_x,
            "BBox Y": self.bbox_y,
            "BBox W": self.bbox_width,
            "BBox H": self.bbox_height,
            "Radius": round(self.enclosing_radius, 2),
        }

    def summary_dict(self) -> dict[str, Any]:
        """Serializable summary without the contour array."""
        data = asdict(self)
        data.pop("contour", None)
        return data


def find_external_contours(binary_mask: np.ndarray) -> list[np.ndarray]:
    """Find external contours on a binary mask.

    Using RETR_EXTERNAL avoids counting nested holes as separate objects.

    Args:
        binary_mask: Binary uint8 mask with white foreground.

    Returns:
        List of contours (each an Nx1x2 int array).
    """
    binary_mask = validate_image_array(binary_mask, source="contour input")
    if binary_mask.ndim != 2:
        raise ValueError("Contour detection expects a 2D binary mask.")

    contours, _ = cv2.findContours(
        binary_mask,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE,
    )
    return list(contours)


def _aspect_ratio(width: int, height: int) -> float:
    """Compute width/height aspect ratio; return 0 if height is zero."""
    if height <= 0:
        return 0.0
    return float(width) / float(height)


def is_valid_coin_contour(
    contour: np.ndarray,
    min_area: float = 500.0,
    max_area: float = 0.0,
    min_circularity: float = 0.70,
    min_aspect_ratio: float = 0.75,
    max_aspect_ratio: float = 1.25,
) -> tuple[bool, dict[str, float]]:
    """Evaluate whether a contour geometrically resembles a coin.

    Filtering criteria:
        - Area within [min_area, max_area] (max_area=0 means no upper bound).
        - Circularity >= min_circularity (circle ≈ 1.0).
        - Bounding-box aspect ratio within [min_aspect_ratio, max_aspect_ratio].
        - Perimeter must be positive.

    Args:
        contour: Single OpenCV contour.
        min_area: Minimum accepted area in pixels.
        max_area: Maximum accepted area; 0 disables the upper limit.
        min_circularity: Minimum circularity threshold.
        min_aspect_ratio: Minimum bbox width/height.
        max_aspect_ratio: Maximum bbox width/height.

    Returns:
        Tuple of (is_valid, metrics_dict).
    """
    area = float(cv2.contourArea(contour))
    perimeter = float(cv2.arcLength(contour, closed=True))
    circularity = safe_circularity(area, perimeter)
    x, y, width, height = cv2.boundingRect(contour)
    aspect = _aspect_ratio(width, height)

    metrics = {
        "area": area,
        "perimeter": perimeter,
        "circularity": circularity,
        "aspect_ratio": aspect,
        "bbox_x": float(x),
        "bbox_y": float(y),
        "bbox_width": float(width),
        "bbox_height": float(height),
    }

    if perimeter <= 0.0:
        return False, metrics
    if area < min_area:
        return False, metrics
    if max_area > 0.0 and area > max_area:
        return False, metrics
    if circularity < min_circularity:
        return False, metrics
    if aspect < min_aspect_ratio or aspect > max_aspect_ratio:
        return False, metrics

    return True, metrics


def detect_coins(
    binary_mask: np.ndarray,
    min_area: float = 500.0,
    max_area: float = 0.0,
    min_circularity: float = 0.70,
    min_aspect_ratio: float = 0.75,
    max_aspect_ratio: float = 1.25,
) -> list[CoinCandidate]:
    """Detect and filter coin-like contours from a binary mask.

    Args:
        binary_mask: Cleaned binary mask (white foreground).
        min_area: Minimum contour area.
        max_area: Maximum contour area (0 = unlimited).
        min_circularity: Minimum circularity.
        min_aspect_ratio: Minimum bounding-box aspect ratio.
        max_aspect_ratio: Maximum bounding-box aspect ratio.

    Returns:
        List of CoinCandidate objects sorted by center Y then center X,
        with sequential coin_id starting at 1.
    """
    contours = find_external_contours(binary_mask)
    accepted: list[CoinCandidate] = []

    for contour in contours:
        valid, metrics = is_valid_coin_contour(
            contour,
            min_area=min_area,
            max_area=max_area,
            min_circularity=min_circularity,
            min_aspect_ratio=min_aspect_ratio,
            max_aspect_ratio=max_aspect_ratio,
        )
        if not valid:
            continue

        (center_x, center_y), radius = cv2.minEnclosingCircle(contour)
        accepted.append(
            CoinCandidate(
                coin_id=0,  # assigned after sorting
                center_x=float(center_x),
                center_y=float(center_y),
                area=metrics["area"],
                perimeter=metrics["perimeter"],
                circularity=metrics["circularity"],
                bbox_x=int(metrics["bbox_x"]),
                bbox_y=int(metrics["bbox_y"]),
                bbox_width=int(metrics["bbox_width"]),
                bbox_height=int(metrics["bbox_height"]),
                enclosing_radius=float(radius),
                contour=contour,
            )
        )

    # Stable reading order: top-to-bottom, then left-to-right.
    accepted.sort(key=lambda c: (c.center_y, c.center_x))
    for index, candidate in enumerate(accepted, start=1):
        candidate.coin_id = index

    return accepted
