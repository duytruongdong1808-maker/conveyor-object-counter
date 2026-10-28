"""Tests for video source opening without requiring camera hardware."""

from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np
import pytest

from conveyor_counter import camera
from conveyor_counter.camera import open_video_source
from scripts import probe_camera


def _write_test_video(path: Path) -> None:
    writer = cv2.VideoWriter(
        str(path), cv2.VideoWriter_fourcc(*"MJPG"), 10.0, (32, 24)
    )
    if not writer.isOpened():
        writer.release()
        pytest.skip("MJPG video writing is unavailable in this OpenCV build")
    try:
        for index in range(4):
            frame = np.full((24, 32, 3), index * 40, dtype=np.uint8)
            writer.write(frame)
    finally:
        writer.release()


def test_open_video_source_reads_generated_video(tmp_path: Path) -> None:
    path = tmp_path / "tiny.avi"
    _write_test_video(path)

    capture = open_video_source(str(path), width=640, height=480, fps=30)
    try:
        assert capture.isOpened()
        ok, frame = capture.read()
        assert ok
        assert frame.shape[:2] == (24, 32)
    finally:
        capture.release()


def test_open_video_source_missing_file_raises(tmp_path: Path) -> None:
    missing_path = tmp_path / "missing.mp4"

    with pytest.raises(FileNotFoundError, match="missing.mp4"):
        open_video_source(str(missing_path))


def test_digit_string_uses_windows_backend_and_applies_camera_settings(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls: list[tuple[object, ...]] = []
    settings: list[tuple[int, float]] = []

    class FakeCapture:
        def isOpened(self) -> bool:
            return True

        def set(self, property_id: int, value: float) -> bool:
            settings.append((property_id, value))
            return True

        def release(self) -> None:
            pass

    def fake_video_capture(*args: object) -> FakeCapture:
        calls.append(args)
        return FakeCapture()

    monkeypatch.setattr(camera.sys, "platform", "win32")
    monkeypatch.setattr(camera.cv2, "VideoCapture", fake_video_capture)

    capture = open_video_source("2", width=640, height=480, fps=30)

    assert capture.isOpened()
    assert calls == [(2, cv2.CAP_MSMF)]
    assert settings == [
        (cv2.CAP_PROP_FRAME_WIDTH, 640.0),
        (cv2.CAP_PROP_FRAME_HEIGHT, 480.0),
        (cv2.CAP_PROP_FPS, 30.0),
    ]


def test_unopened_webcam_raises_clear_runtime_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    released = False

    class FakeCapture:
        def isOpened(self) -> bool:
            return False

        def release(self) -> None:
            nonlocal released
            released = True

    monkeypatch.setattr(camera.cv2, "VideoCapture", lambda *_args: FakeCapture())

    with pytest.raises(RuntimeError, match="Could not open webcam index 7"):
        open_video_source(7)

    assert released


def test_probe_opens_each_webcam_mode_and_saves_snapshots(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    captures = []
    opened_modes: list[tuple[object, dict[str, int]]] = []
    frame = np.zeros((24, 32, 3), dtype=np.uint8)

    class FakeCapture:
        def __init__(self) -> None:
            self.read_count = 0
            self.released = False

        def read(self) -> tuple[bool, np.ndarray | None]:
            self.read_count += 1
            if self.read_count == 1:
                return True, frame
            return False, None

        def get(self, _property_id: int) -> float:
            return 1.0

        def release(self) -> None:
            self.released = True

    def fake_open_source(source: int | str, **settings: int) -> FakeCapture:
        opened_modes.append((source, settings))
        capture = FakeCapture()
        captures.append(capture)
        return capture

    monkeypatch.setattr(probe_camera, "open_video_source", fake_open_source)

    results = probe_camera.probe_modes(0, seconds=0.01, results_dir=tmp_path)

    assert len(results) == 3
    assert opened_modes == [
        (0, {"width": 640, "height": 480}),
        (0, {"width": 1280, "height": 720}),
        (0, {"width": 1920, "height": 1080}),
    ]
    assert all(capture.released for capture in captures)
    assert all(result["actual_frame_shape"] == [24, 32, 3] for result in results)
    assert all(Path(result["snapshot"]).is_file() for result in results)
