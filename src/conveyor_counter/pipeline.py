"""Connect detection, tracking, directional counting and output."""

from __future__ import annotations

from collections.abc import Mapping
import csv
from dataclasses import dataclass
import math
from pathlib import Path
import time

import cv2
import yaml

from .camera import open_video_source
from .centroid_tracker import CentroidTracker
from .detector import ParcelDetector
from .line_counter import LineCounter
from .visualization import draw_overlay


@dataclass(frozen=True)
class PipelineResult:
    """Session totals and zero-based source-frame events."""

    total: int
    frames: int
    events: list[tuple[int, float, int]]
    mean_fps: float
    source_fps: float


def run_pipeline(
    config_path: str | Path, source: int | str | None = None, *, method: str | None = None,
    display: bool | None = None, save_path: str | Path | None = None,
    events_csv: str | Path | None = None, max_frames: int | None = None,
) -> PipelineResult:
    """Run a file or webcam. Each invocation starts a fresh counting session."""
    if max_frames is not None and (
        isinstance(max_frames, bool) or not isinstance(max_frames, int) or max_frames < 0
    ):
        raise ValueError("max_frames must be a non-negative integer")
    with Path(config_path).open(encoding="utf-8") as stream:
        config = yaml.safe_load(stream)
    if not isinstance(config, Mapping):
        raise ValueError("configuration file must contain a YAML mapping")
    for name in ("video", "tracking", "counting", "output"):
        if not isinstance(config.get(name, {}), Mapping):
            raise ValueError(f"config section '{name}' must be a mapping")
    video = config.get("video", {})
    counting = config.get("counting", {})
    output = config.get("output", {})
    if source is None:
        source = video.get("source", 0)
    detector = ParcelDetector.from_config(config, method_override=method)
    tracker = CentroidTracker(**config.get("tracking", {}))
    counter = LineCounter(
        counting.get("line_position", 960),
        counting.get("direction", "right"),
        counting.get("hysteresis_px", 10),
    )
    display = video.get("display", True) if display is None else display
    if save_path is None and output.get("save_video", False):
        save_path = output.get("video_path", "results/annotated.mp4")
    if events_csv is None:
        events_csv = output.get("event_csv_path", "results/events.csv")
    capture = open_video_source(source, width=video.get("width"), height=video.get("height"))
    writer = None
    csv_file = None
    events: list[tuple[int, float, int]] = []
    frames = 0
    paused = False
    preview = None
    started = time.perf_counter()
    try:
        try:
            source_fps = float(capture.get(cv2.CAP_PROP_FPS))
        except (TypeError, ValueError):
            source_fps = 30.0
        if not math.isfinite(source_fps) or source_fps <= 0:
            source_fps = 30.0
        csv_writer = None
        if events_csv is not None:
            csv_path = Path(events_csv).expanduser()
            csv_path.parent.mkdir(parents=True, exist_ok=True)
            csv_file = csv_path.open("w", newline="", encoding="utf-8")
            csv_writer = csv.writer(csv_file)
            csv_writer.writerow(("frame", "time_s", "track_id"))
        while max_frames is None or frames < max_frames:
            if not paused:
                ok, frame = capture.read()
                if not ok or frame is None:
                    break
                timestamp = frames / source_fps
                detections, _ = detector.process(frame)
                tracks = tracker.update(detections)
                for track_id in counter.update(tracks):
                    events.append((frames, timestamp, track_id))
                    if csv_writer is not None:
                        csv_writer.writerow((frames, f"{timestamp:.3f}", track_id))
                frames += 1
                fps = frames / max(time.perf_counter() - started, 1e-9)
                if display or save_path is not None:
                    preview = draw_overlay(frame, tracks, counter.total, counter.line_position,
                                           counter.direction, roi=detector.roi, fps=fps)
                if save_path is not None and writer is None:
                    path = Path(save_path).expanduser()
                    path.parent.mkdir(parents=True, exist_ok=True)
                    height, width = frame.shape[:2]
                    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"),
                                             source_fps, (width, height))
                    if not writer.isOpened():
                        raise RuntimeError(f"Could not create annotated video: {path}")
                if writer is not None:
                    writer.write(preview)
            if display:
                cv2.imshow("Conveyor counter", preview)
                key = cv2.waitKey(30 if paused else 1) & 0xFF
                if key == ord("q"):
                    break
                if key == ord("p"):
                    paused = not paused
                if key == ord("b"):
                    detector.reset()
    finally:
        capture.release()
        if writer is not None:
            writer.release()
        if csv_file is not None:
            csv_file.close()
        if display:
            cv2.destroyAllWindows()
    elapsed = time.perf_counter() - started
    return PipelineResult(
        counter.total, frames, events, frames / max(elapsed, 1e-9), source_fps
    )
