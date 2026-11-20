"""Morphological cleanup and connected-component parcel segmentation."""

from __future__ import annotations

from numbers import Integral
from typing import Any

import cv2
import numpy as np

from .models import Detection


def _validate_mask(binary_mask: Any) -> np.ndarray:
    if not isinstance(binary_mask, np.ndarray):
        raise TypeError("binary_mask must be a NumPy array")
    if binary_mask.dtype != np.uint8:
        raise ValueError("binary_mask must have dtype uint8")
    if binary_mask.ndim != 2:
        raise ValueError("binary_mask must be a 2D single-channel image")
    _, normalized = cv2.threshold(binary_mask, 0, 255, cv2.THRESH_BINARY)
    return normalized


def _validate_kernel(kernel_size: int) -> int:
    if isinstance(kernel_size, bool) or not isinstance(kernel_size, Integral):
        raise ValueError("morphology_kernel must be 0 or a positive odd integer")
    kernel = int(kernel_size)
    if kernel < 0 or (kernel > 1 and kernel % 2 == 0):
        raise ValueError("morphology_kernel must be 0 or a positive odd integer")
    return kernel


def clean_mask(binary_mask: Any, kernel_size: int = 5) -> np.ndarray:
    """Apply opening then closing to a binary mask.

    A kernel of 0 or 1 disables morphology. Larger kernels use a rectangular
    structuring element to remove isolated foreground noise and fill small
    holes while keeping the mask binary.
    """
    mask = _validate_mask(binary_mask)
    size = _validate_kernel(kernel_size)
    if size <= 1:
        return mask

    element = cv2.getStructuringElement(cv2.MORPH_RECT, (size, size))
    opened = cv2.morphologyEx(mask, cv2.MORPH_OPEN, element)
    return cv2.morphologyEx(opened, cv2.MORPH_CLOSE, element)


def suppress_dark_pixels(binary_mask: Any, frame: Any, min_value: int) -> np.ndarray:
    """Clear mask pixels whose brightness (HSV V = max of B, G, R) is below ``min_value``.

    Removes dark moving marks on the belt that differ from the background
    but are never parcels. ``min_value`` 0 disables the filter.
    """
    mask = _validate_mask(binary_mask)
    if isinstance(min_value, bool) or not isinstance(min_value, Integral):
        raise ValueError("min_value must be an integer from 0 through 255")
    if not 0 <= int(min_value) <= 255:
        raise ValueError("min_value must be an integer from 0 through 255")
    if int(min_value) == 0:
        return mask
    if not isinstance(frame, np.ndarray) or frame.shape[:2] != mask.shape:
        raise ValueError("frame must be a NumPy image with the same size as binary_mask")
    if frame.ndim == 3 and frame.shape[2] == 3:
        value = cv2.max(cv2.max(frame[:, :, 0], frame[:, :, 1]), frame[:, :, 2])
    else:
        value = frame.max(axis=2) if frame.ndim == 3 else frame
    mask[value < int(min_value)] = 0
    return mask


def clean_foreground_mask(binary_mask: Any, morphology_kernel: int = 5) -> np.ndarray:
    """Backward-compatible name for :func:`clean_mask`."""
    return clean_mask(binary_mask, morphology_kernel)


def detect_parcels(
    binary_mask: Any,
    min_area: int,
    max_area: int | None = None,
    roi_offset: tuple[int, int] = (0, 0),
    *,
    morphology_kernel: int = 0,
    offset: tuple[int, int] | None = None,
) -> list[Detection]:
    """Return area-filtered 8-connected components in stable y/x order.

    Component geometry is measured in the supplied mask. ``roi_offset=(x, y)``
    restores bounding boxes and centroids to full-frame coordinates after an
    ROI crop. Morphology is disabled by default and can be enabled explicitly
    with ``morphology_kernel``.
    """
    if isinstance(min_area, bool) or not isinstance(min_area, Integral) or min_area < 0:
        raise ValueError("min_area must be a non-negative integer")
    if max_area is not None and (
        isinstance(max_area, bool)
        or not isinstance(max_area, Integral)
        or max_area < min_area
    ):
        raise ValueError("max_area must be an integer greater than or equal to min_area")
    if offset is not None:
        if roi_offset != (0, 0):
            raise ValueError("pass either roi_offset or offset, not both")
        roi_offset = offset
    if (
        not isinstance(roi_offset, tuple)
        or len(roi_offset) != 2
        or any(isinstance(value, bool) or not isinstance(value, Integral) for value in roi_offset)
    ):
        raise ValueError("roi_offset must be an integer (x, y) tuple")
    offset_x, offset_y = (int(value) for value in roi_offset)
    kernel = _validate_kernel(morphology_kernel)
    if kernel <= 1:
        if not isinstance(binary_mask, np.ndarray):
            raise TypeError("binary_mask must be a NumPy array")
        if binary_mask.dtype != np.uint8:
            raise ValueError("binary_mask must have dtype uint8")
        if binary_mask.ndim != 2:
            raise ValueError("binary_mask must be a 2D single-channel image")
        processed_mask = binary_mask
    else:
        processed_mask = clean_mask(binary_mask, kernel)
    count, _labels, stats, centroids = cv2.connectedComponentsWithStats(
        processed_mask, connectivity=8, ltype=cv2.CV_32S
    )

    detections: list[Detection] = []
    for label in range(1, count):
        x, y, width, height, area = (int(value) for value in stats[label])
        if area < min_area or (max_area is not None and area > max_area):
            continue
        center_x, center_y = (float(value) for value in centroids[label])
        detections.append(
            Detection(
                bbox=(x + offset_x, y + offset_y, width, height),
                centroid=(center_x + offset_x, center_y + offset_y),
                area=float(area),
            )
        )

    detections.sort(key=lambda detection: (detection.bbox[1], detection.bbox[0]))
    return detections
