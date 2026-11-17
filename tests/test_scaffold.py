"""Contract tests for the implemented tracker and counter interfaces."""

from conveyor_counter.centroid_tracker import CentroidTracker
from conveyor_counter.line_counter import LineCounter
from conveyor_counter.main import build_parser


def test_cli_accepts_video_source_flag() -> None:
    opts = build_parser().parse_args(["--source", "sample.mp4"])
    assert opts.source == "sample.mp4"


def test_tracker_handles_empty_frame() -> None:
    assert CentroidTracker().update([]) == []


def test_counter_handles_empty_frame() -> None:
    counter = LineCounter(line_position=100)
    assert counter.update([]) == []
    assert counter.total == 0
