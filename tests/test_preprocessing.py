from __future__ import annotations

import numpy as np
import pytest

from conveyor_counter.preprocessing import crop_roi, preprocess_frame


def test_preprocess_accepts_gray_and_converts_bgr() -> None:
    gray = np.arange(25, dtype=np.uint8).reshape(5, 5)
    bgr = np.dstack((gray, gray, gray))

    assert np.array_equal(preprocess_frame(gray, gaussian_kernel=0), gray)
    assert np.array_equal(preprocess_frame(bgr, gaussian_kernel=1), gray)


@pytest.mark.parametrize("kernel", [0, 1])
def test_preprocess_kernel_zero_or_one_disables_blur(kernel: int) -> None:
    frame = np.zeros((7, 7), dtype=np.uint8)
    frame[3, 3] = 255

    assert np.array_equal(preprocess_frame(frame, kernel), frame)


@pytest.mark.parametrize("kernel", [-1, 2, 4])
def test_preprocess_rejects_invalid_gaussian_kernel(kernel: int) -> None:
    with pytest.raises(ValueError, match="gaussian_kernel"):
        preprocess_frame(np.zeros((3, 3), dtype=np.uint8), kernel)


def test_crop_roi_clips_to_frame_and_returns_offset() -> None:
    frame = np.arange(6 * 8, dtype=np.uint8).reshape(6, 8)

    crop, offset = crop_roi(frame, -2, 1, 5, 8)

    assert offset == (0, 1)
    assert np.array_equal(crop, frame[1:6, 0:3])


def test_crop_roi_accepts_tuple_and_rejects_non_intersecting_region() -> None:
    frame = np.zeros((6, 8), dtype=np.uint8)
    crop, offset = crop_roi(frame, (2, 3, 4, 2))
    assert crop.shape == (2, 4)
    assert offset == (2, 3)

    with pytest.raises(ValueError, match="does not intersect"):
        crop_roi(frame, (20, 20, 2, 2))
