"""Stage 8: visualization of detection results on image copies."""

from __future__ import annotations

import cv2
import numpy as np

from src.detection import CoinCandidate
from src.utils import validate_image_array


# BGR colors for OpenCV drawing.
COLOR_GREEN = (0, 200, 0)
COLOR_LABEL_BG = (0, 0, 0)
COLOR_WHITE = (255, 255, 255)


def draw_detections(
    original_bgr: np.ndarray,
    candidates: list[CoinCandidate],
    draw_contour: bool = True,
    draw_circle: bool = True,
    draw_labels: bool = True,
) -> np.ndarray:
    """Draw detection overlays on a copy of the original image.

    The original array is never modified in-place.

    Args:
        original_bgr: Source BGR image.
        candidates: Detected coin candidates.
        draw_contour: Draw the filtered contour outline.
        draw_circle: Draw the minimum enclosing circle.
        draw_labels: Draw coin ID numbers near each center.

    Returns:
        Annotated BGR image copy.
    """
    original_bgr = validate_image_array(original_bgr, source="visualization input")
    annotated = original_bgr.copy()

    for candidate in candidates:
        center = (int(round(candidate.center_x)), int(round(candidate.center_y)))
        radius = int(round(candidate.enclosing_radius))

        if draw_contour and candidate.contour is not None:
            cv2.drawContours(annotated, [candidate.contour], -1, COLOR_GREEN, 2)

        if draw_circle and radius > 0:
            cv2.circle(annotated, center, radius, COLOR_GREEN, 2)

        if draw_labels:
            label = str(candidate.coin_id)
            text_origin = (center[0] - 8, center[1] + 5)
            cv2.putText(
                annotated,
                label,
                text_origin,
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                COLOR_WHITE,
                3,
                cv2.LINE_AA,
            )
            cv2.putText(
                annotated,
                label,
                text_origin,
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                COLOR_GREEN,
                2,
                cv2.LINE_AA,
            )

    # Overlay total count in the top-left corner.
    count_text = f"Coins: {len(candidates)}"
    cv2.rectangle(annotated, (8, 8), (160, 42), COLOR_LABEL_BG, thickness=-1)
    cv2.putText(
        annotated,
        count_text,
        (16, 34),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        COLOR_GREEN,
        2,
        cv2.LINE_AA,
    )

    return annotated


def ensure_bgr_for_display(image: np.ndarray) -> np.ndarray:
    """Ensure a pipeline stage image is 3-channel BGR for consistent display."""
    image = validate_image_array(image)
    if image.ndim == 2:
        return cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
    return image.copy()
