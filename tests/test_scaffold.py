"""Contract tests to ensure placeholder algorithms are not silently used."""

import pytest

from conveyor_counter.centroid_tracker import CentroidTracker
from conveyor_counter.line_counter import LineCounter
from conveyor_counter.main import build_parser


def test_cli_accepts_video_source_flag() -> None:
    opts = build_parser().parse_args(["--source", "sample.mp4"])
    assert opts.source == "sample.mp4"


def test_tracker_explicitly_unimplemented() -> None:
    with pytest.raises(NotImplementedError):
        CentroidTracker().update([])


def test_counter_explicitly_unimplemented() -> None:
    with pytest.raises(NotImplementedError):
        LineCounter(line_y=100).update([])
