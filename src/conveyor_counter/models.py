"""Shared data contracts between detection and tracking modules."""

from dataclasses import dataclass

BBox = tuple[int, int, int, int]
Point = tuple[float, float]


@dataclass(frozen=True, slots=True)
class Detection:
    """Single-frame detection; intentionally has no persistent tracking ID."""

    bbox: BBox               # x, y, width, height
    centroid: Point          # cx, cy, image coordinates
    area: float


@dataclass(frozen=True, slots=True)
class Track:
    """Tracker output; IDs must remain stable between consecutive frames."""

    track_id: int
    centroid: Point
    bbox: BBox
    missing_frames: int = 0
