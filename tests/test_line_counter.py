from __future__ import annotations

import pytest

from conveyor_counter.line_counter import LineCounter
from conveyor_counter.models import Track


def track(track_id: int, x: float, y: float, missing_frames: int = 0) -> Track:
    return Track(track_id, (x, y), (0, 0, 1, 1), missing_frames)


@pytest.mark.parametrize(
    ("direction", "before", "after"),
    [
        ("down", (20, 9), (20, 11)),
        ("up", (20, 11), (20, 9)),
        ("right", (9, 20), (11, 20)),
        ("left", (11, 20), (9, 20)),
    ],
)
def test_crossing_and_reverse_motion(direction, before, after):
    counter = LineCounter(10, direction)
    assert counter.update([track(1, *after)]) == []
    assert counter.update([track(1, *before)]) == []
    assert counter.update([track(1, *after)]) == [1]
    assert counter.total == 1
    assert counter.update([track(1, *before)]) == []
    assert counter.update([track(1, *after)]) == []
    assert counter.total == 1


def test_hysteresis_preserves_start_side_and_requires_strict_edges():
    counter = LineCounter(10, "right", hysteresis_px=2)
    assert counter.update([track(1, 8, 0)]) == []
    assert counter.update([track(1, 13, 0)]) == []
    assert counter.update([track(1, 7, 0)]) == []
    for x in (8, 9, 10, 11, 12, 9, 12):
        assert counter.update([track(1, x, 0)]) == []
    assert counter.update([track(1, 13, 0)]) == [1]


def test_zero_hysteresis_excludes_line_itself():
    counter = LineCounter(10)
    assert counter.update([track(1, 0, 10)]) == []
    assert counter.update([track(1, 0, 11)]) == []
    assert counter.update([track(1, 0, 9)]) == []
    assert counter.update([track(1, 0, 10)]) == []
    assert counter.update([track(1, 0, 11)]) == [1]


def test_missing_tracks_do_not_establish_or_trigger_crossing():
    counter = LineCounter(10, "right")
    assert counter.update([track(1, 9, 0, 1)]) == []
    assert counter.update([track(1, 11, 0)]) == []
    assert counter.update([track(2, 9, 0)]) == []
    assert counter.update([track(2, 11, 0, 1)]) == []
    assert counter.update([track(2, 11, 0)]) == [2]
    assert counter.total == 1


def test_sorted_new_ids_accumulation_and_reset():
    counter = LineCounter(10, "right")
    assert counter.update([track(3, 9, 0), track(1, 9, 0), track(2, 9, 0)]) == []
    assert counter.update([track(3, 11, 0), track(1, 11, 0)]) == [1, 3]
    assert counter.update([]) == []
    assert counter.update([track(2, 11, 0)]) == [2]
    assert counter.total == 3
    counter.reset()
    assert counter.total == 0
    assert counter.update([track(1, 11, 0), track(2, 11, 0)]) == []
    assert counter.update([track(1, 9, 0)]) == []
    assert counter.update([track(1, 11, 0)]) == [1]
    assert counter.total == 1


@pytest.mark.parametrize("direction", ["north", "", None])
def test_invalid_direction(direction):
    with pytest.raises(ValueError, match="up.*down.*left.*right"):
        LineCounter(10, direction)


@pytest.mark.parametrize("position", [True, False, "10", None])
def test_invalid_position(position):
    with pytest.raises((TypeError, ValueError)):
        LineCounter(position)


@pytest.mark.parametrize("hysteresis", [-1, True, "2", None, float("nan")])
def test_invalid_hysteresis(hysteresis):
    with pytest.raises((TypeError, ValueError)):
        LineCounter(10, hysteresis_px=hysteresis)
