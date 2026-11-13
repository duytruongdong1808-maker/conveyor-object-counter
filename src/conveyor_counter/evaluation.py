"""Crossing-time CSVs, one-to-one count metrics, and manual label bookkeeping."""

from __future__ import annotations

from collections.abc import Iterable
import csv
from dataclasses import dataclass, field
import math
from pathlib import Path


def _time(value: float | str) -> float:
    result = float(value)
    if not math.isfinite(result) or result < 0:
        raise ValueError("time must be finite and nonnegative")
    return result


def _read_times(path: str | Path, header: list[str]) -> list[float]:
    times = []
    with Path(path).open(newline="", encoding="utf-8") as stream:
        reader = csv.reader(stream)
        if next(reader, None) != header:
            raise ValueError(f"{path}: expected header {','.join(header)}")
        for row_number, row in enumerate(reader, 2):
            try:
                if len(row) != len(header):
                    raise ValueError("incorrect number of columns")
                times.append(_time(row[header.index("time_s")]))
                if "frame" in header:
                    if int(row[0]) < 0 or int(row[2]) < 0:
                        raise ValueError("frame and track_id must be nonnegative integers")
            except (ValueError, TypeError) as exc:
                raise ValueError(f"{path}: bad row {row_number}: {exc}") from exc
    return sorted(times)


def read_ground_truth(path: str | Path) -> list[float]:
    """Read sorted crossing times from a time_s,note CSV."""
    return _read_times(path, ["time_s", "note"])


def read_events(path: str | Path) -> list[float]:
    """Read sorted crossing times from a frame,time_s,track_id CSV."""
    return _read_times(path, ["frame", "time_s", "track_id"])


def write_ground_truth(
    path: str | Path, times: Iterable[float], notes: Iterable[str] | None = None,
) -> None:
    """Write labels chronologically, keeping each optional note with its time."""
    values = [_time(value) for value in times]
    comments = [""] * len(values) if notes is None else list(notes)
    if len(comments) != len(values):
        raise ValueError("notes must have the same length as times")
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["time_s", "note"])
        writer.writerows(sorted(zip(values, comments), key=lambda row: row[0]))


@dataclass(frozen=True)
class CountMetrics:
    """Count accuracy and immutable (predicted time, true time) match pairs."""

    tp: int
    fp: int
    fn: int
    precision: float
    recall: float
    f1: float
    true_count: int
    predicted_count: int
    count_error: int
    matched_pairs: tuple[tuple[float, float], ...]


def match_events(
    predicted: Iterable[float], truth: Iterable[float], tolerance_s: float = 0.5,
) -> CountMetrics:
    """Maximise the number of inclusive-tolerance matches in sorted time order.

    If the earliest times are too far apart, the earlier cannot match any later
    item in the other list, so discard it. Otherwise match them: in any optimal
    solution their partners can be exchanged to pair these earliest items
    without losing a match (the other pair remains within the same tolerance).
    Induction on the remaining suffixes proves maximum cardinality. This does
    not minimise timing error among equally large matchings.
    """
    tolerance = _time(tolerance_s)
    predictions = sorted(_time(value) for value in predicted)
    truths = sorted(_time(value) for value in truth)
    i = j = 0
    pairs = []
    while i < len(predictions) and j < len(truths):
        p, t = predictions[i], truths[j]
        if abs(p - t) <= tolerance:
            pairs.append((p, t))
            i += 1
            j += 1
        elif p < t:
            i += 1
        else:
            j += 1
    tp = len(pairs)
    fp, fn = len(predictions) - tp, len(truths) - tp
    precision = tp / len(predictions) if predictions else 0.0
    recall = tp / len(truths) if truths else 0.0
    f1 = 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else 0.0
    return CountMetrics(tp, fp, fn, precision, recall, f1, len(truths),
                        len(predictions), len(predictions) - len(truths), tuple(pairs))


@dataclass
class CrossingLabels:
    """Non-GUI labeller state; undo follows recording order, even after seeking."""

    fps: float
    times: list[float] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not math.isfinite(self.fps) or self.fps <= 0:
            raise ValueError("video FPS must be finite and positive")

    def record(self, frame_index: int) -> None:
        """Record the displayed zero-based frame's time."""
        self.times.append(_time(frame_index / self.fps))

    def undo(self) -> None:
        """Remove the last recorded crossing, if any."""
        if self.times:
            self.times.pop()

    def step(self, frame_index: int, direction: int) -> int:
        """Return a neighbouring frame index, clamped to video start."""
        return max(0, frame_index + direction)
