"""Frame preprocessing and clipped region-of-interest helpers."""

from __future__ import annotations

from collections.abc import Mapping
from numbers import Integral
from typing import Any

import cv2
import numpy as np


Roi = Mapping[str, int] | tuple[int, int, int, int] | None


def _validate_image(frame: Any) -> np.ndarray:
    if not isinstance(frame, np.ndarray):
        raise TypeError("frame must be a NumPy array")
    if frame.dtype != np.uint8:
        raise ValueError("frame must have dtype uint8")
    if frame.ndim == 2:
        return frame
    if frame.ndim == 3 and frame.shape[2] == 3:
        return frame
    raise ValueError("frame must be a grayscale or 3-channel BGR image")


def preprocess_frame(frame: Any, gaussian_kernel: int = 5) -> np.ndarray:
    """Convert a uint8 grayscale/BGR frame to grayscale and optionally blur it.

    A kernel of 0 or 1 disables smoothing. Larger kernels must be positive odd
    integers, as required by OpenCV's Gaussian blur operation.
    """
    image = _validate_image(frame)
    if isinstance(gaussian_kernel, bool) or not isinstance(gaussian_kernel, Integral):
        raise ValueError("gaussian_kernel must be 0 or a positive odd integer")
    kernel = int(gaussian_kernel)
    if kernel < 0 or (kernel > 1 and kernel % 2 == 0):
        raise ValueError("gaussian_kernel must be 0 or a positive odd integer")

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if image.ndim == 3 else image
    if kernel <= 1:
        return gray.copy()
    return cv2.GaussianBlur(gray, (kernel, kernel), 0)


def crop_roi(
    frame: Any,
    x: int | Roi = None,
    y: int | None = None,
    width: int | None = None,
    height: int | None = None,
    *,
    roi: Roi = None,
) -> tuple[np.ndarray, tuple[int, int]]:
    """Crop an ROI after clipping it to the image and return its image offset.

    Coordinates can be supplied as positional ``x, y, width, height`` values,
    a 4-item tuple, or a mapping with those four keys. For compatibility,
    ``roi=...`` accepts the tuple or mapping forms too. Coordinates may extend
    beyond the frame; the crop is clipped to the visible image. The returned
    offset is the clipped crop's ``(x, y)`` origin in the input frame, so
    component coordinates can be restored to frame coordinates.
    """
    image = _validate_image(frame)
    if roi is not None:
        if x is not None or y is not None or width is not None or height is not None:
            raise ValueError("pass either roi or x, y, width, and height")
        coordinates = roi
    elif isinstance(x, Mapping) or isinstance(x, tuple):
        if y is not None or width is not None or height is not None:
            raise ValueError("pass either roi or x, y, width, and height")
        coordinates = x
    elif x is None and y is None and width is None and height is None:
        return image, (0, 0)
    else:
        if x is None or y is None or width is None or height is None:
            raise ValueError("x, y, width, and height must all be supplied")
        coordinates = (x, y, width, height)

    if isinstance(coordinates, Mapping):
        try:
            values = (
                coordinates["x"],
                coordinates["y"],
                coordinates["width"],
                coordinates["height"],
            )
        except KeyError as exc:
            raise ValueError("roi mapping must contain x, y, width, and height") from exc
    elif isinstance(coordinates, tuple) and len(coordinates) == 4:
        values = coordinates
    else:
        raise TypeError("ROI must be a mapping, a 4-item tuple, or x, y, width, height")

    if any(isinstance(value, bool) or not isinstance(value, Integral) for value in values):
        raise ValueError("roi coordinates and dimensions must be integers")
    x, y, width, height = (int(value) for value in values)
    if width <= 0 or height <= 0:
        raise ValueError("roi width and height must be positive")

    frame_height, frame_width = image.shape[:2]
    x1 = max(0, x)
    y1 = max(0, y)
    x2 = min(frame_width, x + width)
    y2 = min(frame_height, y + height)
    if x1 >= x2 or y1 >= y2:
        raise ValueError("roi does not intersect the frame")

    return image[y1:y2, x1:x2], (x1, y1)
