"""Centroid-based object association (Member 2)."""

from .models import Detection, Track


class CentroidTracker:
    """TODO Week 2–3: match detections across frames with stable IDs."""

    def __init__(self, max_match_distance: float = 80.0, max_missing_frames: int = 8):
        self.max_match_distance = max_match_distance
        self.max_missing_frames = max_missing_frames

    def update(self, detections: list[Detection]) -> list[Track]:
        """Return active tracks for this frame (not implemented yet)."""
        raise NotImplementedError("Centroid tracking has not been implemented.")
