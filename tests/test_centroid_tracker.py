from __future__ import annotations

import pytest

from conveyor_counter.centroid_tracker import CentroidTracker
from conveyor_counter.models import Detection, Track


def detection(x: float, y: float = 0, bbox: tuple[int, int, int, int] = (0, 0, 2, 2)) -> Detection:
    return Detection(bbox=bbox, centroid=(x, y), area=4)


def test_one_object_moves_with_stable_id_and_updated_bbox() -> None:
    tracker = CentroidTracker()
    assert tracker.update([detection(0)]) == [Track(1, (0, 0), (0, 0, 2, 2))]
    assert tracker.update([detection(3, 4, (2, 3, 4, 5))]) == [Track(1, (3, 4), (2, 3, 4, 5))]


def test_parallel_objects_keep_ids_when_detection_order_changes() -> None:
    tracker = CentroidTracker(max_match_distance=10)
    tracker.update([detection(0), detection(100)])
    assert [t.centroid for t in tracker.update([detection(105), detection(5)])] == [(5, 0), (105, 0)]


def test_jump_beyond_threshold_creates_new_id_and_boundary_matches() -> None:
    tracker = CentroidTracker(max_match_distance=5)
    tracker.update([detection(0)])
    assert tracker.update([detection(3, 4)])[0].track_id == 1
    tracks = tracker.update([detection(9, 4)])
    assert [(t.track_id, t.missing_frames) for t in tracks] == [(1, 1), (2, 0)]


@pytest.mark.parametrize('gap', [1, 2, 3])
def test_short_gap_preserves_track_and_resets_missing(gap: int) -> None:
    tracker = CentroidTracker(max_missing_frames=3)
    original = tracker.update([detection(0)])[0]
    for missing in range(1, gap + 1):
        assert tracker.update([]) == [Track(1, original.centroid, original.bbox, missing)]
    assert tracker.update([detection(1)]) == [Track(1, (1, 0), original.bbox, 0)]
    assert original.missing_frames == 0


def test_removal_and_ids_are_never_reused() -> None:
    tracker = CentroidTracker(max_missing_frames=1)
    tracker.update([detection(0)])
    assert tracker.update([])[0].missing_frames == 1
    assert tracker.update([]) == []
    assert tracker.update([detection(0)])[0].track_id == 2


def test_zero_missing_frames_removes_immediately() -> None:
    tracker = CentroidTracker(max_missing_frames=0)
    tracker.update([detection(0)])
    assert tracker.update([]) == []


def test_equal_distances_break_ties_by_track_id_then_detection_index() -> None:
    tracker = CentroidTracker()
    tracker.update([detection(-1), detection(1)])
    tracks = tracker.update([detection(0, 1), detection(0, -1)])
    assert [(t.track_id, t.centroid) for t in tracks] == [(1, (0, 1)), (2, (0, -1))]


def test_greedy_matching_uses_all_pairs_in_distance_order() -> None:
    tracker = CentroidTracker(max_match_distance=10)
    tracker.update([detection(0), detection(3)])
    tracks = tracker.update([detection(2), detection(4)])
    assert [(t.track_id, t.centroid) for t in tracks] == [(1, (4, 0)), (2, (2, 0))]


def test_reset_clears_tracks_and_restarts_ids() -> None:
    tracker = CentroidTracker()
    tracker.update([detection(0), detection(10)])
    tracker.reset()
    assert tracker.update([]) == []
    assert tracker.update([detection(20)])[0].track_id == 1


@pytest.mark.parametrize('value', [True, False, 0, -1, '1', None, float('nan')])
def test_invalid_match_distance(value: object) -> None:
    with pytest.raises(ValueError):
        CentroidTracker(max_match_distance=value)


@pytest.mark.parametrize('value', [True, False, -1, 1.0, '1', None])
def test_invalid_missing_frames(value: object) -> None:
    with pytest.raises(ValueError):
        CentroidTracker(max_missing_frames=value)
