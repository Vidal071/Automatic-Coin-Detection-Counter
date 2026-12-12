"""Unit tests for contour filtering and coin detection."""

from __future__ import annotations

import cv2
import numpy as np

from src.detection import detect_coins, is_valid_coin_contour
from src.utils import safe_circularity


def test_safe_circularity_zero_perimeter():
    assert safe_circularity(100.0, 0.0) == 0.0


def test_safe_circularity_perfect_circle_near_one():
    # Area = pi r^2, perimeter = 2 pi r → circularity = 1
    radius = 50.0
    area = np.pi * radius * radius
    perimeter = 2.0 * np.pi * radius
    value = safe_circularity(area, perimeter)
    assert abs(value - 1.0) < 1e-6


def test_detect_single_circular_blob():
    mask = np.zeros((200, 200), dtype=np.uint8)
    cv2.circle(mask, (100, 100), 40, 255, thickness=-1)
    coins = detect_coins(mask, min_area=100, min_circularity=0.7)
    assert len(coins) == 1
    assert coins[0].coin_id == 1
    assert coins[0].circularity >= 0.7


def test_reject_small_noise_blob():
    mask = np.zeros((200, 200), dtype=np.uint8)
    cv2.circle(mask, (100, 100), 40, 255, thickness=-1)
    cv2.circle(mask, (20, 20), 3, 255, thickness=-1)
    coins = detect_coins(mask, min_area=500, min_circularity=0.7)
    assert len(coins) == 1


def test_reject_rectangle():
    mask = np.zeros((200, 200), dtype=np.uint8)
    cv2.rectangle(mask, (30, 40), (160, 100), 255, thickness=-1)
    contour, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    valid, metrics = is_valid_coin_contour(contour[0], min_area=100, min_circularity=0.8)
    assert valid is False
    assert metrics["area"] > 0
