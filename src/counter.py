"""Stage 7: coin counting from validated detection candidates."""

from __future__ import annotations

from src.detection import CoinCandidate


def count_coins(candidates: list[CoinCandidate]) -> int:
    """Count the number of validated coin candidates.

    Each accepted contour is counted exactly once. Duplicate counting of nested
    contours is already avoided by using RETR_EXTERNAL during detection.

    Args:
        candidates: List of CoinCandidate objects from detect_coins().

    Returns:
        Integer coin count (>= 0).
    """
    if not candidates:
        return 0
    return len(candidates)


def average_circularity(candidates: list[CoinCandidate]) -> float | None:
    """Compute mean circularity across detected coins.

    Args:
        candidates: Validated coin candidates.

    Returns:
        Average circularity, or None when the list is empty.
    """
    if not candidates:
        return None
    total = sum(candidate.circularity for candidate in candidates)
    return float(total / len(candidates))
