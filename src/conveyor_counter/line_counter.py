"""Directional virtual-line counting (Member 2)."""

from .models import Track


class LineCounter:
    """TODO Week 3–4: ensure each track ID is counted at most once."""

    def __init__(self, line_y: float, direction: str = "down"):
        if direction not in {"up", "down"}:
            raise ValueError("direction must be either 'up' or 'down'")
        self.line_y = line_y
        self.direction = direction
        self.total = 0

    def update(self, tracks: list[Track]) -> int:
        """Return cumulative crossing count (not implemented yet)."""
        raise NotImplementedError("Line counting has not been implemented.")
