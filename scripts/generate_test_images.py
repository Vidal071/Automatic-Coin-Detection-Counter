"""Generate reproducible synthetic coin images for automated testing.

Synthetic images are for algorithm verification only. They must NOT be claimed
as evidence of accuracy on real-world coin photographs.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Callable
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

OUTPUT_DIR = ROOT / "dataset" / "sample_images"


def _blank(width: int = 640, height: int = 480, color: int = 220) -> np.ndarray:
    """Create a solid grayscale background converted to BGR."""
    gray = np.full((height, width), color, dtype=np.uint8)
    return cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)


def _draw_coin(
    image: np.ndarray,
    center: tuple[int, int],
    radius: int,
    intensity: int = 40,
) -> None:
    """Draw a filled dark circle representing a coin."""
    cv2.circle(image, center, radius, (intensity, intensity, intensity), thickness=-1)
    # Subtle rim to make the edge slightly more realistic.
    cv2.circle(image, center, radius, (intensity + 30, intensity + 30, intensity + 30), thickness=2)


def image_one_coin() -> np.ndarray:
    """TC-001: single centered coin."""
    image = _blank()
    _draw_coin(image, (320, 240), 60)
    return image


def image_five_coins() -> np.ndarray:
    """TC-002: five well-separated coins."""
    image = _blank()
    centers = [(140, 140), (320, 140), (500, 140), (220, 340), (420, 340)]
    for center in centers:
        _draw_coin(image, center, 45)
    return image


def image_no_coins() -> np.ndarray:
    """TC-003: plain background without coins."""
    return _blank()


def image_with_noise() -> np.ndarray:
    """TC-004: one coin plus small noise blobs that must be rejected."""
    image = _blank()
    _draw_coin(image, (320, 240), 55)
    rng = np.random.default_rng(42)
    for _ in range(40):
        x = int(rng.integers(20, 620))
        y = int(rng.integers(20, 460))
        r = int(rng.integers(2, 6))
        cv2.circle(image, (x, y), r, (30, 30, 30), thickness=-1)
    return image


def image_uneven_lighting() -> np.ndarray:
    """TC-005: coins under a horizontal intensity gradient."""
    height, width = 480, 640
    # Milder gradient keeps local contrast recoverable by adaptive threshold.
    gradient = np.tile(np.linspace(120, 220, width, dtype=np.float32), (height, 1))
    gray = gradient.astype(np.uint8)
    image = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
    for center in [(160, 240), (320, 240), (480, 240)]:
        _draw_coin(image, center, 50, intensity=35)
    return image


def image_touching_coins() -> np.ndarray:
    """TC-006: two coins that touch / slightly overlap.

    Expected academic outcome: merged contour often fails geometric filters
    or counts as a single object — a known limitation without watershed.
    """
    image = _blank()
    _draw_coin(image, (285, 240), 55)
    _draw_coin(image, (355, 240), 55)
    return image


def image_non_circular() -> np.ndarray:
    """TC-010: rectangular and elongated objects that should be filtered out."""
    image = _blank()
    cv2.rectangle(image, (80, 80), (220, 180), (40, 40, 40), thickness=-1)
    cv2.ellipse(image, (420, 260), (90, 30), 0, 0, 360, (40, 40, 40), thickness=-1)
    # One valid coin as control.
    _draw_coin(image, (320, 380), 40)
    return image


def image_three_coins_small() -> np.ndarray:
    """Additional sample: three smaller coins for general demos."""
    image = _blank(width=480, height=360)
    for center in [(120, 180), (240, 180), (360, 180)]:
        _draw_coin(image, center, 35)
    return image


GENERATORS: dict[str, Callable[[], np.ndarray]] = {
    "tc001_one_coin.png": image_one_coin,
    "tc002_five_coins.png": image_five_coins,
    "tc003_no_coins.png": image_no_coins,
    "tc004_noise.png": image_with_noise,
    "tc005_uneven_lighting.png": image_uneven_lighting,
    "tc006_touching_coins.png": image_touching_coins,
    "tc010_non_circular.png": image_non_circular,
    "demo_three_coins.png": image_three_coins_small,
}


# Expected counts for synthetic evaluation (not real-world accuracy claims).
SYNTHETIC_GROUND_TRUTH: dict[str, int] = {
    "tc001_one_coin.png": 1,
    "tc002_five_coins.png": 5,
    "tc003_no_coins.png": 0,
    "tc004_noise.png": 1,
    "tc005_uneven_lighting.png": 3,
    "tc006_touching_coins.png": 2,  # may fail if merged — documented as limitation
    "tc010_non_circular.png": 1,
    "demo_three_coins.png": 3,
}


def generate_all(output_dir: Path = OUTPUT_DIR) -> list[Path]:
    """Write all synthetic sample images to disk."""
    output_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for filename, generator in GENERATORS.items():
        path = output_dir / filename
        image = generator()
        cv2.imwrite(str(path), image)
        written.append(path)
    return written


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic coin test images.")
    parser.add_argument(
        "--output",
        type=Path,
        default=OUTPUT_DIR,
        help="Output directory for generated images.",
    )
    args = parser.parse_args()
    paths = generate_all(args.output)
    print(f"Generated {len(paths)} synthetic images in {args.output}")
    for path in paths:
        print(f"  - {path.name}")


if __name__ == "__main__":
    main()
