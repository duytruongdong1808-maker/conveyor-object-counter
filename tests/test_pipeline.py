"""End-to-end tests using real synthetic video input."""

from __future__ import annotations

import csv
from pathlib import Path

import cv2
import numpy as np
import pytest
import yaml

from conveyor_counter.pipeline import run_pipeline


@pytest.fixture
def synthetic_video(tmp_path: Path) -> tuple[Path, Path]:
    source = tmp_path / "input.mp4"
    writer = cv2.VideoWriter(str(source), cv2.VideoWriter_fourcc(*"mp4v"), 20, (160, 120))
    assert writer.isOpened()
    try:
        for index in range(45):
            frame = np.zeros((120, 160, 3), dtype=np.uint8)
            if index >= 5:
                x = 5 + 3 * (index - 5)
                cv2.rectangle(frame, (x, 25), (x + 16, 40), (255, 255, 255), -1)
                cv2.rectangle(frame, (x, 75), (x + 16, 90), (255, 255, 255), -1)
            writer.write(frame)
    finally:
        writer.release()
    config = {
        "video": {"display": False},
        "preprocessing": {"gaussian_kernel": 0},
        "foreground": {"init_frames": 5, "threshold": 30, "learning_rate": 0},
        "segmentation": {"morphology_kernel": 0, "min_area": 100, "max_area": 600},
        "tracking": {"max_match_distance": 15, "max_missing_frames": 2},
        "counting": {"line_position": 80, "direction": "right", "hysteresis_px": 3},
        "output": {"event_csv_path": str(tmp_path / "configured.csv")},
    }
    path = tmp_path / "config.yaml"
    path.write_text(yaml.safe_dump(config), encoding="utf-8")
    return source, path


@pytest.mark.parametrize("objects", [1, 2])
def test_pipeline_counts_crossings(synthetic_video, tmp_path, objects):
    source, config_path = synthetic_video
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    if objects == 1:
        config["roi"] = {"x": 0, "y": 0, "width": 160, "height": 60}
    config_path.write_text(yaml.safe_dump(config), encoding="utf-8")
    events_path = tmp_path / "events.csv"
    saved = tmp_path / "annotated.mp4"
    result = run_pipeline(config_path, str(source), events_csv=events_path, save_path=saved)
    assert result.total == objects
    assert result.frames == 45
    assert result.mean_fps > 0
    assert len(result.events) == objects
    with events_path.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.reader(stream))
    assert rows[0] == ["frame", "time_s", "track_id"]
    assert len(rows) == objects + 1
    for row, event in zip(rows[1:], result.events):
        assert row == [str(event[0]), f"{event[0] / 20:.3f}", str(event[2])]
    capture = cv2.VideoCapture(str(saved))
    try:
        assert capture.get(cv2.CAP_PROP_FRAME_COUNT) == 45
        assert capture.get(cv2.CAP_PROP_FPS) == 20
        ok, frame = capture.read()
        assert ok and frame.shape == (120, 160, 3)
    finally:
        capture.release()


def test_pipeline_counts_crossing_during_startup_without_future_frames(tmp_path):
    source = tmp_path / "startup-crossing.mp4"
    writer = cv2.VideoWriter(str(source), cv2.VideoWriter_fourcc(*"mp4v"), 20, (160, 120))
    assert writer.isOpened()
    try:
        for index in range(30):
            frame = np.zeros((120, 160, 3), dtype=np.uint8)
            if index >= 1:
                x = 35 + 3 * (index - 1)
                cv2.rectangle(frame, (x, 45), (x + 16, 60), (255, 255, 255), -1)
            writer.write(frame)
    finally:
        writer.release()

    config = {
        "video": {"display": False},
        "roi": {"x": 0, "y": 0, "width": 160, "height": 120},
        "preprocessing": {"gaussian_kernel": 0},
        "foreground": {"init_frames": 1, "threshold": 30, "learning_rate": 0,
                       "relearn_fraction": None},
        "segmentation": {"morphology_kernel": 0, "min_area": 100,
                         "max_area": 600, "min_value": 0},
        "tracking": {"max_match_distance": 15, "max_missing_frames": 2},
        "counting": {"line_position": 80, "direction": "right", "hysteresis_px": 3},
        "output": {"event_csv_path": str(tmp_path / "events.csv")},
    }
    config_path = tmp_path / "startup-config.yaml"
    config_path.write_text(yaml.safe_dump(config), encoding="utf-8")
    result = run_pipeline(config_path, str(source), events_csv=tmp_path / "events.csv")

    assert result.total == 1
    assert len(result.events) == 1
    assert result.events[0][0] < 20  # Crossing is before the old 150-frame warm-up ends.


def test_pipeline_frame_limit_and_configured_csv(synthetic_video, tmp_path):
    source, config = synthetic_video
    result = run_pipeline(config, str(source), max_frames=4)
    assert result.frames == 4
    assert result.total == 0
    assert result.events == []
    assert (tmp_path / "configured.csv").read_text(encoding="utf-8") == "frame,time_s,track_id\n"


def test_cli_runs_pipeline(synthetic_video, monkeypatch, capsys):
    from conveyor_counter.main import main

    source, config = synthetic_video
    configured_threads = []
    monkeypatch.setattr(cv2, "getNumThreads", lambda: 16)
    monkeypatch.setattr(cv2, "setNumThreads", configured_threads.append)
    monkeypatch.setattr("sys.argv", ["conveyor-counter", "--source", str(source),
                                    "--config", str(config), "--no-display", "--max-frames", "4"])
    assert main() == 0
    summary = capsys.readouterr().out
    assert "total=0" in summary and "frames=4" in summary and "mean_fps=" in summary
    assert "opencv_threads=8" in summary
    assert configured_threads == [8]


def test_cli_reports_missing_source_with_error_exit(synthetic_video, monkeypatch, capsys, tmp_path):
    from conveyor_counter.main import main

    _, config = synthetic_video
    missing = tmp_path / "missing.mp4"
    monkeypatch.setattr("sys.argv", [
        "conveyor-counter", "--source", str(missing), "--config", str(config), "--no-display"
    ])
    with pytest.raises(SystemExit) as error:
        main()
    assert error.value.code == 2
    assert "Video file does not exist" in capsys.readouterr().err


def test_each_run_starts_a_new_counting_session(synthetic_video, tmp_path):
    source, config = synthetic_video
    events_path = tmp_path / "session.csv"
    first = run_pipeline(config, str(source), events_csv=events_path)
    second = run_pipeline(config, str(source), events_csv=events_path)
    assert first.total == second.total == 2
    assert first.events == second.events
    with events_path.open(newline="", encoding="utf-8") as stream:
        assert len(list(csv.reader(stream))) == 3


def test_display_controls(synthetic_video, monkeypatch):
    from conveyor_counter import pipeline

    source, config = synthetic_video
    resets = []
    shown = []
    keys = iter(map(ord, "ppbbq"))
    detector_reset = pipeline.ParcelDetector.reset

    def reset_detector(self):
        resets.append("background")
        detector_reset(self)

    monkeypatch.setattr(pipeline.ParcelDetector, "reset", reset_detector)
    monkeypatch.setattr(cv2, "imshow", lambda name, frame: shown.append(frame.copy()))
    monkeypatch.setattr(cv2, "waitKey", lambda delay: next(keys))
    closed = []
    monkeypatch.setattr(cv2, "destroyAllWindows", lambda: closed.append(True))
    result = run_pipeline(config, str(source), display=True)
    assert result.frames == 4  # Pausing must not consume a source frame.
    assert len(shown) == 5
    assert resets == ["background", "background"]
    assert closed == [True]


def test_webcam_time_uses_source_frame_and_fps_fallback(synthetic_video, monkeypatch):
    from conveyor_counter import pipeline

    source, config = synthetic_video
    real_capture = cv2.VideoCapture(str(source))

    class Webcam:
        def read(self):
            return real_capture.read()

        def get(self, prop):
            return float("nan")

        def release(self):
            real_capture.release()

    monkeypatch.setattr(pipeline, "open_video_source", lambda *args, **kwargs: Webcam())
    result = run_pipeline(config, "0")
    assert result.total == 2
    assert all(time_s == frame / 30 for frame, time_s, _ in result.events)
    assert result.source_fps == 30
    assert not real_capture.isOpened()


def test_capture_released_after_processing_error(synthetic_video, monkeypatch):
    from conveyor_counter import pipeline

    source, config = synthetic_video
    capture = cv2.VideoCapture(str(source))
    monkeypatch.setattr(pipeline, "open_video_source", lambda *args, **kwargs: capture)

    def fail(self, frame):
        raise RuntimeError("processing failed")

    monkeypatch.setattr(pipeline.ParcelDetector, "process", fail)
    with pytest.raises(RuntimeError, match="processing failed"):
        run_pipeline(config, str(source))
    assert not capture.isOpened()
