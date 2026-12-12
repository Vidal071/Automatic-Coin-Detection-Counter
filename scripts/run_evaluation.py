"""Evaluate coin counting against ground-truth counts for a set of images.

Metrics:
    Absolute Counting Error = |actual - predicted|
    MAE = mean of absolute counting errors
    Exact Count Accuracy = (# images with zero error) / (# images) * 100%

Accuracy is only computed when ground truth is provided.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config import DetectionConfig, default_config
from src.pipeline import run_pipeline
from src.utils import ImageValidationError, load_image_bgr

DEFAULT_OUTPUT = ROOT / "results" / "test_results" / "evaluation_results.csv"


def load_ground_truth(path: Path) -> dict[str, int]:
    """Load ground truth mapping from JSON: {\"filename.png\": count, ...}."""
    with path.open(encoding="utf-8") as handle:
        data = json.load(handle)
    return {str(key): int(value) for key, value in data.items()}


def evaluate_image(
    image_path: Path,
    actual_count: int | None,
    config: DetectionConfig,
) -> dict:
    """Run detection on one image and compare with optional ground truth."""
    start = time.perf_counter()
    try:
        image = load_image_bgr(image_path)
        result = run_pipeline(image, config=config)
        predicted = result.coin_count
        status = "OK"
        error_message = ""
    except (ImageValidationError, ValueError, FileNotFoundError) as exc:
        predicted = None
        status = "ERROR"
        error_message = str(exc)
        result = None

    elapsed = time.perf_counter() - start

    if actual_count is None or predicted is None:
        abs_error = None
        exact = None
    else:
        abs_error = abs(actual_count - predicted)
        exact = abs_error == 0

    return {
        "image": image_path.name,
        "actual_count": actual_count if actual_count is not None else "",
        "predicted_count": predicted if predicted is not None else "",
        "absolute_counting_error": abs_error if abs_error is not None else "",
        "exact_match": exact if exact is not None else "",
        "processing_time_sec": round(
            result.processing_time_sec if result is not None else elapsed,
            4,
        ),
        "status": status,
        "error_message": error_message,
    }


def summarize(rows: list[dict]) -> dict:
    """Compute MAE and exact-count accuracy when ground truth is available."""
    comparable = [
        row
        for row in rows
        if row["absolute_counting_error"] != "" and row["status"] == "OK"
    ]
    if not comparable:
        return {
            "num_images": len(rows),
            "num_comparable": 0,
            "mae": None,
            "exact_count_accuracy_pct": None,
            "note": "Ground truth tidak tersedia atau tidak ada baris yang dapat dibandingkan.",
        }

    errors = [int(row["absolute_counting_error"]) for row in comparable]
    exact_hits = sum(1 for row in comparable if row["exact_match"] is True)
    mae = sum(errors) / len(errors)
    accuracy = (exact_hits / len(comparable)) * 100.0
    return {
        "num_images": len(rows),
        "num_comparable": len(comparable),
        "mae": round(mae, 4),
        "exact_count_accuracy_pct": round(accuracy, 2),
        "note": "Metrik dihitung hanya pada gambar dengan ground truth jumlah koin.",
    }


def write_csv(rows: list[dict], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "image",
        "actual_count",
        "predicted_count",
        "absolute_counting_error",
        "exact_match",
        "processing_time_sec",
        "status",
        "error_message",
    ]
    with output_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def write_markdown_summary(summary: dict, rows: list[dict], output_path: Path) -> None:
    lines = [
        "# Evaluation Results",
        "",
        f"- Number of images: {summary['num_images']}",
        f"- Comparable images (with ground truth): {summary['num_comparable']}",
        f"- MAE: {summary['mae'] if summary['mae'] is not None else 'N/A'}",
        (
            f"- Exact Count Accuracy: "
            f"{summary['exact_count_accuracy_pct']}%"
            if summary["exact_count_accuracy_pct"] is not None
            else "- Exact Count Accuracy: N/A"
        ),
        f"- Note: {summary['note']}",
        "",
        "| Image | Actual | Predicted | Abs Error | Exact | Time (s) | Status |",
        "|---|---:|---:|---:|---|---:|---|",
    ]
    for row in rows:
        lines.append(
            f"| {row['image']} | {row['actual_count']} | {row['predicted_count']} | "
            f"{row['absolute_counting_error']} | {row['exact_match']} | "
            f"{row['processing_time_sec']} | {row['status']} |"
        )
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate coin counting performance.")
    parser.add_argument(
        "--images",
        type=Path,
        default=ROOT / "dataset" / "sample_images",
        help="Directory containing images to evaluate.",
    )
    parser.add_argument(
        "--ground-truth",
        type=Path,
        default=None,
        help="Optional JSON file mapping filename -> actual coin count.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="CSV output path.",
    )
    parser.add_argument(
        "--threshold-method",
        choices=["otsu", "adaptive"],
        default="otsu",
    )
    args = parser.parse_args()

    ground_truth: dict[str, int] = {}
    if args.ground_truth is not None:
        ground_truth = load_ground_truth(args.ground_truth)

    image_paths = sorted(
        [
            path
            for path in args.images.iterdir()
            if path.suffix.lower() in {".jpg", ".jpeg", ".png"}
        ]
    )
    if not image_paths:
        raise SystemExit(f"No images found in {args.images}")

    config = default_config()
    config.threshold_method = args.threshold_method

    # For uneven lighting synthetic images, adaptive may be more appropriate;
    # evaluation still uses the requested global method for consistency.
    rows = [
        evaluate_image(path, ground_truth.get(path.name), config)
        for path in image_paths
    ]
    summary = summarize(rows)
    write_csv(rows, args.output)
    md_path = args.output.with_suffix(".md")
    write_markdown_summary(summary, rows, md_path)

    print(f"Wrote CSV: {args.output}")
    print(f"Wrote Markdown: {md_path}")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
