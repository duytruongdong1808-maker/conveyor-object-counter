"""Count evaluation and non-GUI labelling contracts."""

from __future__ import annotations

from dataclasses import FrozenInstanceError
import csv
import os
from pathlib import Path
import subprocess
import sys

import cv2
import numpy as np
import pytest
import yaml

from conveyor_counter.evaluation import (
    CrossingLabels, match_events, read_events, read_ground_truth, write_ground_truth,
)


@pytest.mark.parametrize("predicted,truth,expected", [
    ([], [], (0, 0, 0)), ([], [1], (0, 0, 1)), ([1], [], (0, 1, 0)),
    ([2, 1], [1, 2], (2, 0, 0)), ([1, 2, 4], [1, 2], (2, 1, 0)),
    ([1], [1, 3], (1, 0, 1)), ([1.5], [1], (1, 0, 0)),
    ([0.8, 1.2], [1], (1, 1, 0)), ([0.5, 1], [1, 1.5], (2, 0, 0)),
    ([1, 1], [1, 1], (2, 0, 0)),
])
def test_matching(predicted, truth, expected):
    metrics = match_events(predicted, truth)
    assert (metrics.tp, metrics.fp, metrics.fn) == expected
    assert metrics.true_count == len(truth)
    assert metrics.predicted_count == len(predicted)
    assert metrics.count_error == len(predicted) - len(truth)
    assert len(metrics.matched_pairs) == metrics.tp


def test_metrics_and_immutability():
    metrics = match_events([1, 2, 8], [1, 2, 4, 5])
    assert metrics.precision == pytest.approx(2 / 3)
    assert metrics.recall == 0.5
    assert metrics.f1 == pytest.approx(4 / 7)
    assert metrics.matched_pairs == ((1.0, 1.0), (2.0, 2.0))
    with pytest.raises(FrozenInstanceError):
        metrics.tp = 0
    empty = match_events([], [])
    assert (empty.precision, empty.recall, empty.f1) == (0, 0, 0)


@pytest.mark.parametrize("value", [-1, float("nan"), float("inf")])
def test_invalid_times_and_tolerance(value):
    with pytest.raises(ValueError):
        match_events([value], [])
    with pytest.raises(ValueError):
        match_events([], [], tolerance_s=value)


def test_csv_round_trip(tmp_path):
    path = tmp_path / "labels" / "clip.csv"
    write_ground_truth(path, [2, 1], ["box, rotated", "ghi chú"])
    assert path.read_text(encoding="utf-8").startswith("time_s,note\n")
    assert read_ground_truth(path) == [1, 2]
    assert '"box, rotated"' in path.read_text(encoding="utf-8")
    write_ground_truth(path, [])
    assert read_ground_truth(path) == []
    write_ground_truth(path, [0, 1])
    assert read_ground_truth(path) == [0, 1]
    with pytest.raises(ValueError, match="notes"):
        write_ground_truth(path, [1], [])


@pytest.mark.parametrize("reader,header", [
    (read_ground_truth, "time_s,note"), (read_events, "frame,time_s,track_id"),
])
def test_bad_headers(tmp_path, reader, header):
    path = tmp_path / "bad.csv"
    for content in ("", "wrong,header\n", header + ",extra\n"):
        path.write_text(content, encoding="utf-8")
        with pytest.raises(ValueError, match="header"):
            reader(path)


@pytest.mark.parametrize("row", ["0,no,1", "0,nan,1", "0,-1,1", "bad,1,1", "0,1,x", "0,1", "0,1,1,extra"])
def test_bad_event_rows(tmp_path, row):
    path = tmp_path / "events.csv"
    path.write_text("frame,time_s,track_id\n" + row + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="row 2"):
        read_events(path)


def test_read_events(tmp_path):
    path = tmp_path / "events.csv"
    path.write_text("frame,time_s,track_id\n60,2,4\n30,1,2\n", encoding="utf-8")
    assert read_events(path) == [1, 2]


@pytest.mark.parametrize("row", ["bad,box", "inf,box", "-1,box", "1", "1,box,extra"])
def test_bad_truth_rows(tmp_path, row):
    path = tmp_path / "truth.csv"
    path.write_text("time_s,note\n" + row + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="row 2"):
        read_ground_truth(path)


def test_label_record_undo_and_step():
    labels = CrossingLabels(10.0)
    labels.record(3)
    labels.record(1)
    labels.undo()
    assert labels.times == [0.3]
    labels.undo()
    labels.undo()
    assert labels.times == []
    assert labels.step(0, -1) == 0
    assert labels.step(3, 1) == 4
    with pytest.raises(ValueError, match="FPS"):
        CrossingLabels(0)


def test_video_clis_export_warmed_stages_and_comparison(tmp_path):
    from conveyor_counter.detector import ParcelDetector
    from conveyor_counter.preprocessing import crop_roi, preprocess_frame

    source = tmp_path / "clip.avi"
    writer = cv2.VideoWriter(str(source), cv2.VideoWriter_fourcc(*"MJPG"), 10, (64, 48))
    assert writer.isOpened()
    for index in range(5):
        frame = np.full((48, 64, 3), 20, dtype=np.uint8)
        if index >= 2:
            frame[12:30, 20:40] = 60
        writer.write(frame)
    writer.release()
    config = {"roi": {"x": 4, "y": 4, "width": 56, "height": 40},
              "foreground": {"init_frames": 2, "threshold": 10},
              "segmentation": {"min_area": 5, "min_value": 100}}
    config_path = tmp_path / "config.yaml"
    config_path.write_text(yaml.safe_dump(config), encoding="utf-8")
    root = Path(__file__).resolve().parents[1]

    def run(script, *args):
        env = os.environ.copy()
        env["PYTHONPATH"] = os.pathsep.join(
            value for value in (str(root / "src"), env.get("PYTHONPATH", "")) if value
        )
        return subprocess.run([sys.executable, str(root / "scripts" / script),
                               "--source", str(source), "--config", str(config_path), *args],
                              check=True, capture_output=True, text=True, env=env)

    output = tmp_path / "figures"
    run("export_figures.py", "--times", "0.3", "0.1", "--out", str(output))
    assert len(list(output.glob("*.png"))) == 10
    capture = cv2.VideoCapture(str(source))
    detector = ParcelDetector(config)
    raw_detector = ParcelDetector(config)
    try:
        for _ in range(4):
            ok, frame = capture.read()
            assert ok
            _, expected_clean = detector.process(frame)
            cropped, _ = crop_roi(frame, raw_detector.roi)
            expected_gray = preprocess_frame(cropped, raw_detector.gaussian_kernel)
            expected_raw = raw_detector.background.apply(expected_gray)
    finally:
        capture.release()
    assert np.any(expected_raw)
    for name, expected in (("1_input", frame), ("2_gray", expected_gray),
                           ("3_foreground_raw", expected_raw), ("4_mask_clean", expected_clean)):
        actual = cv2.imread(str(output / f"clip_0.3s_{name}.png"), cv2.IMREAD_UNCHANGED)
        np.testing.assert_array_equal(actual, expected)
    table = tmp_path / "comparison.csv"
    run("compare_detectors.py", "--csv", str(table))
    with table.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    assert [row["method"] for row in rows] == ["median", "mog2"]
    for row in rows:
        assert int(row["frames"]) == 5
        assert sum(int(row[key]) for key in ("zero", "one", "two_or_more")) == 5
        assert float(row["processing_fps"]) > 0
