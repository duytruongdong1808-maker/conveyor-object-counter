"""Directional virtual-line counting."""

from __future__ import annotations

import math

from .models import Track


class LineCounter:
    """Count each track once after it crosses the line in the chosen direction."""

    def __init__(self, line_position: float, direction: str = "right", hysteresis_px: float = 0.0):
        if (isinstance(line_position, bool) or not isinstance(line_position, (int, float))
                or not math.isfinite(line_position)):
            raise TypeError("line_position must be an int or float")
        if direction not in ("up", "down", "left", "right"):
            raise ValueError("direction must be one of: up, down, left, right")
        if (isinstance(hysteresis_px, bool) or not isinstance(hysteresis_px, (int, float))
                or not math.isfinite(hysteresis_px)):
            raise TypeError("hysteresis_px must be an int or float")
        if not hysteresis_px >= 0:
            raise ValueError("hysteresis_px must be non-negative")
        self.line_position = line_position
        self.direction = direction
        self.hysteresis_px = hysteresis_px
        self.reset()

    def update(self, tracks: list[Track]) -> list[int]:
        """Return the sorted IDs newly counted in this update."""
        newly_counted: list[int] = []
        seen_before: set[int] = set()
        increasing = self.direction in ("down", "right")
        axis = 1 if self.direction in ("down", "up") else 0
        for track in tracks:
            if track.missing_frames > 0 or track.track_id in self._counted:
                continue
            coordinate = track.centroid[axis]
            before = coordinate < self.line_position - self.hysteresis_px if increasing else coordinate > self.line_position + self.hysteresis_px
            after = coordinate > self.line_position + self.hysteresis_px if increasing else coordinate < self.line_position - self.hysteresis_px
            if before:
                seen_before.add(track.track_id)
            elif after and track.track_id in self._seen_before:
                self._counted.add(track.track_id)
                newly_counted.append(track.track_id)
        self._seen_before.update(seen_before)
        self.total += len(newly_counted)
        return sorted(newly_counted)

    def reset(self) -> None:
        """Clear the count and all remembered track IDs."""
        self.total = 0
        self._seen_before: set[int] = set()
        self._counted: set[int] = set()
