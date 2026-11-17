"""Overlay drawing preserves source frames and supports every direction."""

import numpy as np
import pytest

from conveyor_counter.models import Track
from conveyor_counter.visualization import draw_overlay


@pytest.mark.parametrize("direction", ["up", "down", "left", "right"])
@pytest.mark.parametrize("tracks", [[], [Track(1, (100, 100), (80, 80, 40, 40)),
                                         Track(2, (220, 140), (200, 120, 40, 40), 1)]])
def test_overlay_copy_and_line(direction, tracks):
    frame = np.zeros((240, 320, 3), dtype=np.uint8)
    original = frame.copy()
    output = draw_overlay(frame, tracks, 3, 160, direction,
                          roi={"x": 10, "y": 10, "width": 300, "height": 220}, fps=30)
    assert output.shape == frame.shape
    assert output.dtype == frame.dtype
    assert np.array_equal(frame, original)
    assert not np.shares_memory(output, frame)
    assert np.any(output[200, 160] if direction in ("left", "right") else output[160, 280])
