"""Directional virtual-line counting."""

from __future__ import annotations

from .models import Track


class LineCounter:
    """Count each track once after it crosses the line in the chosen direction."""

    def __init__(self, position: float, direction: str = "down", hysteresis_px: float = 0.0):
        if not isinstance(position, (int, float)) or isinstance(position, bool):
            raise TypeError("position must be an int or float")
        if direction not in ("up", "down", "left", "right"):
            raise ValueError("direction must be one of: up, down, left, right")
        if not isinstance(hysteresis_px, (int, float)) or isinstance(hysteresis_px, bool):
            raise TypeError("hysteresis_px must be an int or float")
        if not hysteresis_px >= 0:
            raise ValueError("hysteresis_px must be non-negative")
        self.position = position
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
            before = coordinate < self.position - self.hysteresis_px if increasing else coordinate > self.position + self.hysteresis_px
            after = coordinate > self.position + self.hysteresis_px if increasing else coordinate < self.position - self.hysteresis_px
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
