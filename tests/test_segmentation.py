from __future__ import annotations

import numpy as np
import pytest

from conveyor_counter.segmentation import clean_mask, detect_parcels, suppress_dark_pixels


def test_detect_parcels_filters_area_restores_roi_offset_and_sorts() -> None:
    mask = np.zeros((12, 16), dtype=np.uint8)
    mask[8:10, 10:13] = 255  # area 6, bottom-right
    mask[1:4, 2:5] = 255  # area 9, top-left
    mask[5, 7] = 255  # area 1, filtered

    detections = detect_parcels(mask, 2, 9, (20, 30))

    assert [detection.bbox for detection in detections] == [
        (22, 31, 3, 3),
        (30, 38, 3, 2),
    ]
    assert [detection.area for detection in detections] == [9.0, 6.0]
    assert detections[0].centroid == (23.0, 32.0)


def test_connected_components_uses_eight_connectivity() -> None:
    mask = np.array([[255, 0], [0, 255]], dtype=np.uint8)

    detections = detect_parcels(mask, min_area=2)

    assert len(detections) == 1
    assert detections[0].area == 2.0
    assert detections[0].bbox == (0, 0, 2, 2)


def test_morphology_opens_noise_then_closes_small_holes() -> None:
    mask = np.zeros((13, 13), dtype=np.uint8)
    mask[3:10, 3:10] = 255
    mask[6, 6] = 0
    mask[1, 1] = 255

    cleaned = clean_mask(mask, kernel_size=3)

    assert cleaned[1, 1] == 0
    assert cleaned[6, 6] == 255
    assert cleaned[5:8, 5:8].all()


def test_clean_mask_normalizes_nonzero_values_and_preserves_input() -> None:
    mask = np.array([[0, 1, 127, 255]], dtype=np.uint8)
    original = mask.copy()

    cleaned = clean_mask(mask, kernel_size=0)

    np.testing.assert_array_equal(cleaned, np.array([[0, 255, 255, 255]], dtype=np.uint8))
    np.testing.assert_array_equal(mask, original)


def test_suppress_dark_pixels_uses_max_bgr_channel_and_preserves_input() -> None:
    mask = np.full((1, 3), 255, dtype=np.uint8)
    original = mask.copy()
    frame = np.array([[[69, 0, 0], [0, 70, 0], [0, 0, 255]]], dtype=np.uint8)

    result = suppress_dark_pixels(mask, frame, min_value=70)

    np.testing.assert_array_equal(result, np.array([[0, 255, 255]], dtype=np.uint8))
    np.testing.assert_array_equal(mask, original)


def test_detect_parcels_accepts_nonzero_uint8_mask_without_mutating() -> None:
    mask = np.array([[0, 1, 1], [0, 0, 0]], dtype=np.uint8)
    original = mask.copy()

    detections = detect_parcels(mask, min_area=2, max_area=2)

    assert len(detections) == 1
    assert detections[0].area == 2.0
    np.testing.assert_array_equal(mask, original)


def test_segmentation_rejects_invalid_area_ranges_and_kernel() -> None:
    mask = np.zeros((2, 2), dtype=np.uint8)
    with pytest.raises(ValueError, match="min_area"):
        detect_parcels(mask, min_area=-1)
    with pytest.raises(ValueError, match="max_area"):
        detect_parcels(mask, min_area=3, max_area=2)
    with pytest.raises(ValueError, match="morphology_kernel"):
        clean_mask(mask, kernel_size=2)
