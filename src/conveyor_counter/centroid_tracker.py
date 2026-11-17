"""Centroid-based object association (Member 2)."""

from __future__ import annotations

from math import hypot

from .models import Detection, Track


class CentroidTracker:
    """Match detections across frames using greedy centroid distances."""

    def __init__(self, max_match_distance: float = 80.0, max_missing_frames: int = 8):
        if (isinstance(max_match_distance, bool)
                or not isinstance(max_match_distance, (int, float))
                or not max_match_distance > 0):
            raise ValueError("max_match_distance must be a number greater than zero")
        if (isinstance(max_missing_frames, bool)
                or not isinstance(max_missing_frames, int)
                or max_missing_frames < 0):
            raise ValueError("max_missing_frames must be a non-negative integer")
        self.max_match_distance = max_match_distance
        self.max_missing_frames = max_missing_frames
        self.reset()

    def reset(self) -> None:
        """Clear active tracks and restart ID allocation."""
        self._tracks: dict[int, Track] = {}
        self._next_id = 1

    def update(self, detections: list[Detection]) -> list[Track]:
        """Associate detections and return all active tracks in ID order."""
        pairs = sorted(
            (hypot(track.centroid[0] - detection.centroid[0],
                   track.centroid[1] - detection.centroid[1]), track_id, index)
            for track_id, track in self._tracks.items()
            for index, detection in enumerate(detections)
        )
        matched_tracks: set[int] = set()
        matched_detections: set[int] = set()
        updated: dict[int, Track] = {}
        for distance, track_id, index in pairs:
            if distance > self.max_match_distance:
                break
            if track_id in matched_tracks or index in matched_detections:
                continue
            detection = detections[index]
            updated[track_id] = Track(track_id, detection.centroid, detection.bbox)
            matched_tracks.add(track_id)
            matched_detections.add(index)

        for track_id, track in self._tracks.items():
            if track_id not in matched_tracks:
                missing = track.missing_frames + 1
                if missing <= self.max_missing_frames:
                    updated[track_id] = Track(track_id, track.centroid, track.bbox, missing)

        for index, detection in enumerate(detections):
            if index not in matched_detections:
                track_id = self._next_id
                self._next_id += 1
                updated[track_id] = Track(track_id, detection.centroid, detection.bbox)

        self._tracks = updated
        return [updated[track_id] for track_id in sorted(updated)]
