"""Live/video preview for the configured parcel detection pipeline."""

from __future__ import annotations

import argparse
from collections.abc import Mapping
from pathlib import Path
import time
from typing import Any

import cv2
import numpy as np
import yaml

from conveyor_counter.camera import open_video_source
from conveyor_counter.detector import ParcelDetector
from conveyor_counter.preprocessing import crop_roi


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Preview parcel detections on a camera or video.")
    parser.add_argument("--source", default=0, help="Webcam index or prerecorded video path")
    parser.add_argument("--config", default="config/default.yaml", help="YAML config path")
    parser.add_argument(
        "--method",
        choices=("background_difference", "median", "mog2"),
        help="Override foreground.method from the config",
    )
    parser.add_argument("--save", metavar="PATH", help="Save the side-by-side preview video")
    return parser


def _load_config(path: str) -> Mapping[str, Any]:
    with Path(path).open("r", encoding="utf-8") as config_file:
        config = yaml.safe_load(config_file)
    if not isinstance(config, Mapping):
        raise ValueError("configuration file must contain a YAML mapping")
    return config


def _draw_roi(frame: np.ndarray, roi: Any) -> None:
    if roi is None:
        return
    cropped, (x, y) = crop_roi(frame, roi)
    height, width = cropped.shape[:2]
    cv2.rectangle(frame, (x, y), (x + width - 1, y + height - 1), (255, 180, 0), 2)


def _draw_detections(frame: np.ndarray, detections: list[Any]) -> None:
    for detection in detections:
        x, y, width, height = detection.bbox
        cx, cy = (int(round(value)) for value in detection.centroid)
        cv2.rectangle(frame, (x, y), (x + width - 1, y + height - 1), (0, 220, 0), 2)
        cv2.circle(frame, (cx, cy), 4, (0, 0, 255), -1)


def _compose_preview(frame: np.ndarray, mask: np.ndarray, fps: float) -> np.ndarray:
    annotated = frame.copy()
    mask_color = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
    frame_height, frame_width = annotated.shape[:2]
    mask_height, mask_width = mask_color.shape[:2]
    scale = min(frame_height / mask_height, frame_width / mask_width)
    target_width = max(1, int(round(mask_width * scale)))
    target_height = max(1, int(round(mask_height * scale)))
    mask_color = cv2.resize(mask_color, (target_width, target_height), interpolation=cv2.INTER_NEAREST)
    mask_panel = np.zeros_like(annotated)
    mask_panel[:target_height, :target_width] = mask_color

    cv2.putText(
        annotated,
        f"FPS: {fps:.1f}",
        (12, 28),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.75,
        (0, 255, 255),
        2,
        cv2.LINE_AA,
    )
    cv2.putText(
        mask_panel,
        "Foreground mask",
        (12, 28),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 255),
        2,
        cv2.LINE_AA,
    )
    return np.hstack((annotated, mask_panel))


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    config = _load_config(args.config)
    video = config.get("video", {})
    if not isinstance(video, Mapping):
        raise ValueError("config section 'video' must be a mapping")
    width = video.get("width")
    height = video.get("height")
    capture = open_video_source(args.source, width=width, height=height)
    detector = ParcelDetector.from_config(config, method_override=args.method)
    writer: cv2.VideoWriter | None = None
    paused = False
    fps = 0.0
    previous_time: float | None = None
    preview: np.ndarray | None = None
    window_name = "Parcel detector preview"

    try:
        while True:
            if not paused:
                ok, frame = capture.read()
                if not ok or frame is None:
                    break
                detections, mask = detector.process(frame)
                _draw_roi(frame, detector.roi)
                _draw_detections(frame, detections)

                now = time.perf_counter()
                if previous_time is not None and now > previous_time:
                    instant_fps = 1.0 / (now - previous_time)
                    fps = instant_fps if fps == 0.0 else 0.9 * fps + 0.1 * instant_fps
                previous_time = now
                preview = _compose_preview(frame, mask, fps)
                if args.save and writer is None:
                    output_path = Path(args.save).expanduser()
                    output_path.parent.mkdir(parents=True, exist_ok=True)
                    source_fps = float(capture.get(cv2.CAP_PROP_FPS))
                    output_fps = source_fps if np.isfinite(source_fps) and source_fps > 0 else 30.0
                    preview_height, preview_width = preview.shape[:2]
                    writer = cv2.VideoWriter(
                        str(output_path),
                        cv2.VideoWriter_fourcc(*"mp4v"),
                        output_fps,
                        (preview_width, preview_height),
                    )
                    if not writer.isOpened():
                        raise RuntimeError(f"Could not create preview video: {output_path}")
                if writer is not None:
                    writer.write(preview)

            if preview is not None:
                cv2.imshow(window_name, preview)
            key = cv2.waitKey(30 if paused else 1) & 0xFF
            if key == ord("q"):
                break
            if key == ord("b"):
                detector.reset()
            if key == ord("p"):
                paused = not paused
    finally:
        capture.release()
        if writer is not None:
            writer.release()
        cv2.destroyAllWindows()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
