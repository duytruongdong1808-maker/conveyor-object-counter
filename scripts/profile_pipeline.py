"""Measure per-stage CPU time for the headless video-counting pipeline."""

from __future__ import annotations

import argparse
from collections import defaultdict
import json
from pathlib import Path
import time

import cv2

from conveyor_counter import detector as detector_module
from conveyor_counter import pipeline
from conveyor_counter import segmentation as segmentation_module
from conveyor_counter.foreground_detection import BackgroundModel


class TimedCapture:
    def __init__(self, capture, totals: dict[str, float]) -> None:
        self.capture = capture
        self.totals = totals

    def get(self, property_id: int) -> float:
        return self.capture.get(property_id)

    def read(self):
        started = time.perf_counter()
        result = self.capture.read()
        self.totals["decode_read_s"] += time.perf_counter() - started
        return result

    def release(self) -> None:
        self.capture.release()


class TimedWriter:
    def __init__(self, writer, totals: dict[str, float]) -> None:
        self.writer = writer
        self.totals = totals

    def isOpened(self) -> bool:
        return self.writer.isOpened()

    def write(self, frame) -> None:
        started = time.perf_counter()
        self.writer.write(frame)
        self.totals["encode_write_s"] += time.perf_counter() - started

    def release(self) -> None:
        self.writer.release()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, help="Video file path or webcam index")
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--events", required=True, type=Path)
    parser.add_argument("--save-video", type=Path, help="Optional annotated MP4 output")
    parser.add_argument("--opencv-threads", type=int, help="Override OpenCV worker-thread count")
    parser.add_argument("--max-frames", type=int, help="Optional profiling frame limit")
    args = parser.parse_args(argv)

    if args.opencv_threads is not None:
        cv2.setNumThreads(args.opencv_threads)

    totals: dict[str, float] = defaultdict(float)
    original_open = pipeline.open_video_source
    original_detect = pipeline.ParcelDetector.process
    original_track = pipeline.CentroidTracker.update
    original_count = pipeline.LineCounter.update
    original_overlay = pipeline.draw_overlay
    original_writer = pipeline.cv2.VideoWriter
    detector_originals = {
        (detector_module, "crop_roi"): detector_module.crop_roi,
        (detector_module, "preprocess_frame"): detector_module.preprocess_frame,
        (BackgroundModel, "apply"): BackgroundModel.apply,
        (detector_module, "suppress_dark_pixels"): detector_module.suppress_dark_pixels,
        (detector_module, "clean_mask"): detector_module.clean_mask,
        (segmentation_module, "clean_mask"): segmentation_module.clean_mask,
        (detector_module, "detect_parcels"): detector_module.detect_parcels,
        (segmentation_module.cv2, "connectedComponentsWithStats"):
            segmentation_module.cv2.connectedComponentsWithStats,
    }

    def timed_stage(name, function):
        def call(*call_args, **call_kwargs):
            started = time.perf_counter()
            try:
                return function(*call_args, **call_kwargs)
            finally:
                totals[name] += time.perf_counter() - started
        return call

    for (owner, name), function in detector_originals.items():
        setattr(owner, name, timed_stage(f"detector_{name}_s", function))

    def open_source(*open_args, **open_kwargs):
        started = time.perf_counter()
        capture = original_open(*open_args, **open_kwargs)
        totals["source_open_s"] += time.perf_counter() - started
        return TimedCapture(capture, totals)

    def detect(self, frame):
        started = time.perf_counter()
        result = original_detect(self, frame)
        totals["foreground_detection_s"] += time.perf_counter() - started
        return result

    def track(self, detections):
        started = time.perf_counter()
        result = original_track(self, detections)
        totals["tracking_s"] += time.perf_counter() - started
        return result

    def count(self, tracks):
        started = time.perf_counter()
        result = original_count(self, tracks)
        totals["counting_s"] += time.perf_counter() - started
        return result

    def overlay(*overlay_args, **overlay_kwargs):
        started = time.perf_counter()
        result = original_overlay(*overlay_args, **overlay_kwargs)
        totals["overlay_s"] += time.perf_counter() - started
        return result

    def writer_factory(*writer_args, **writer_kwargs):
        writer = original_writer(*writer_args, **writer_kwargs)
        return TimedWriter(writer, totals)

    pipeline.open_video_source = open_source
    pipeline.ParcelDetector.process = detect
    pipeline.CentroidTracker.update = track
    pipeline.LineCounter.update = count
    pipeline.draw_overlay = overlay
    pipeline.cv2.VideoWriter = writer_factory
    started = time.perf_counter()
    try:
        result = pipeline.run_pipeline(
            args.config,
            args.source,
            display=False,
            events_csv=args.events,
            save_path=args.save_video,
            max_frames=args.max_frames,
        )
    finally:
        pipeline.open_video_source = original_open
        pipeline.ParcelDetector.process = original_detect
        pipeline.CentroidTracker.update = original_track
        pipeline.LineCounter.update = original_count
        pipeline.draw_overlay = original_overlay
        pipeline.cv2.VideoWriter = original_writer
        for (owner, name), function in detector_originals.items():
            setattr(owner, name, function)
    wall_s = time.perf_counter() - started
    accounted_s = sum(totals.values())
    report = {
        "source": args.source,
        "config": str(args.config),
        "frames": result.frames,
        "count": result.total,
        "source_fps": result.source_fps,
        "pipeline_mean_fps": result.mean_fps,
        "opencv_threads": cv2.getNumThreads(),
        "wall_s_including_setup": wall_s,
        "stage_seconds": dict(totals),
        "detector_substages_inclusive_s": {
            name: seconds for name, seconds in totals.items() if name.startswith("detector_")
        },
        "unaccounted_wall_s": max(0.0, wall_s - accounted_s),
        "stage_ms_per_frame": {
            name: round(seconds * 1000 / max(result.frames, 1), 3)
            for name, seconds in totals.items()
        },
        "video_write_included": args.save_video is not None,
        "annotated_output": str(args.save_video) if args.save_video else None,
        "events_csv": str(args.events),
    }
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
