"""Draw tracking and counting annotations on a copy of a frame."""

from __future__ import annotations

import cv2
import numpy as np

from .models import Track
from .preprocessing import Roi, crop_roi


def draw_overlay(
    frame: np.ndarray, tracks: list[Track], total: int, line_position: float,
    direction: str, *, roi: Roi = None, fps: float | None = None,
) -> np.ndarray:
    """Annotate full-frame coordinates with width-scaled, outlined text."""
    if direction not in ("up", "down", "left", "right"):
        raise ValueError("direction must be one of: up, down, left, right")
    annotated = frame.copy()
    height, width = frame.shape[:2]
    scale = max(0.5, width / 1280)
    thickness = max(1, round(2 * scale))

    def text(label: str, point: tuple[int, int], size: float = 1.0,
             color: tuple[int, int, int] = (255, 255, 255)) -> None:
        cv2.putText(annotated, label, point, cv2.FONT_HERSHEY_SIMPLEX,
                    scale * size, (0, 0, 0), thickness + 3, cv2.LINE_AA)
        cv2.putText(annotated, label, point, cv2.FONT_HERSHEY_SIMPLEX,
                    scale * size, color, thickness, cv2.LINE_AA)

    if roi is not None:
        cropped, (x, y) = crop_roi(frame, roi)
        rh, rw = cropped.shape[:2]
        cv2.rectangle(annotated, (x, y), (x + rw - 1, y + rh - 1), (255, 180, 0), thickness)
    position = round(line_position)
    if direction in ("left", "right"):
        cv2.line(annotated, (position, 0), (position, height - 1), (0, 255, 255), thickness)
    else:
        cv2.line(annotated, (0, position), (width - 1, position), (0, 255, 255), thickness)
    text(f"Direction: {direction}", (round(12 * scale), round(102 * scale)), 0.65)
    for track in tracks:
        x, y, bw, bh = track.bbox
        color = (0, 110, 0) if track.missing_frames > 0 else (0, 255, 0)
        cv2.rectangle(annotated, (x, y), (x + bw - 1, y + bh - 1), color, thickness)
        center = tuple(round(value) for value in track.centroid)
        cv2.circle(annotated, center, max(2, round(4 * scale)), color, -1)
        text(f"ID {track.track_id}", (max(0, x), max(round(22 * scale), y - 6)), 0.65, color)
    text(f"Count: {total}", (round(12 * scale), round(38 * scale)), 1.2)
    if fps is not None:
        text(f"FPS: {fps:.1f}", (round(12 * scale), round(72 * scale)), 0.75)
    return annotated
