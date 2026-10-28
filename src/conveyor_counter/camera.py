"""Video source helpers for webcams and prerecorded clips."""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

import cv2


def _validate_camera_setting(name: str, value: int | float | None) -> None:
    if value is None:
        return
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a positive number")
    if not math.isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be a positive number")
    if name in {"width", "height"} and int(value) != value:
        raise ValueError(f"{name} must be a positive integer")


def open_video_source(
    source: int | str,
    *,
    width: int | None = None,
    height: int | None = None,
    fps: float | None = None,
) -> Any:
    """Open a webcam index or a prerecorded video file with OpenCV.

    Integer sources and strings containing only digits select a webcam. The
    optional capture settings apply only to webcams. On Windows, Media
    Foundation is selected explicitly: with the Brio 105, DirectShow stays on
    uncompressed YUY2 and drops 1280x720 to about 5 FPS, while Media
    Foundation delivers 30 FPS.
    """
    if isinstance(source, bool) or not isinstance(source, (int, str)):
        raise TypeError("source must be a webcam index or a video path")

    if isinstance(source, int):
        if source < 0:
            raise ValueError("webcam index must be non-negative")
        camera_index: int | None = source
        video_path: str | None = None
    else:
        if source.isdigit():
            camera_index = int(source)
            video_path = None
        else:
            camera_index = None
            path = Path(source).expanduser()
            if not path.exists():
                raise FileNotFoundError(f"Video file does not exist: {path}")
            video_path = str(path)

    requested_settings = {"width": width, "height": height, "fps": fps}
    if camera_index is not None:
        for name, value in requested_settings.items():
            _validate_camera_setting(name, value)

    if camera_index is not None:
        if sys.platform == "win32":
            capture = cv2.VideoCapture(camera_index, cv2.CAP_MSMF)
        else:
            capture = cv2.VideoCapture(camera_index)
        description = f"webcam index {camera_index}"
    else:
        capture = cv2.VideoCapture(video_path)
        description = f"video file {video_path}"

    if not capture.isOpened():
        capture.release()
        raise RuntimeError(f"Could not open {description}")

    if camera_index is not None:
        camera_properties = (
            (width, cv2.CAP_PROP_FRAME_WIDTH),
            (height, cv2.CAP_PROP_FRAME_HEIGHT),
            (fps, cv2.CAP_PROP_FPS),
        )
        for value, property_id in camera_properties:
            if value is not None:
                capture.set(property_id, float(value))

    return capture
