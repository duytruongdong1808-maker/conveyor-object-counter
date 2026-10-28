"""Smoke tests for the shared detection/track interfaces."""

from conveyor_counter.models import Detection, Track


def test_detection_contract() -> None:
    item = Detection(bbox=(10, 20, 30, 40), centroid=(25.0, 40.0), area=1200.0)
    assert item.bbox == (10, 20, 30, 40)
    assert item.centroid == (25.0, 40.0)


def test_track_has_unique_identifier_field() -> None:
    track = Track(track_id=7, centroid=(1.0, 2.0), bbox=(0, 0, 2, 4))
    assert track.track_id == 7
    assert track.missing_frames == 0
