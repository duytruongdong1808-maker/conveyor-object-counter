"""Command-line entry point for video and webcam counting."""

from __future__ import annotations

import argparse

import cv2
import yaml

from .pipeline import run_pipeline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="conveyor-counter",
        description="Detect, track and count parcels crossing a virtual line.",
    )
    parser.add_argument("--source", help="Webcam index or video file path (defaults to config)")
    parser.add_argument("--config", default="config/default.yaml", help="YAML config path")
    parser.add_argument("--method", choices=("background_difference", "median", "mog2"))
    parser.add_argument("--save", metavar="PATH", help="Save annotated video")
    parser.add_argument("--events", metavar="PATH", help="Write counting events CSV")
    parser.add_argument("--no-display", action="store_true", help="Run headless")
    parser.add_argument("--max-frames", type=int, metavar="N", help="Stop after N frames")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    opencv_threads = max(1, min(cv2.getNumThreads(), 8))
    cv2.setNumThreads(opencv_threads)
    try:
        result = run_pipeline(
            args.config, args.source, method=args.method,
            display=False if args.no_display else None, save_path=args.save,
            events_csv=args.events, max_frames=args.max_frames,
        )
    except (OSError, RuntimeError, TypeError, ValueError, yaml.YAMLError) as exc:
        parser.exit(2, f"{parser.prog}: error: {exc}\n")
    print(
        f"total={result.total} frames={result.frames} "
        f"mean_fps={result.mean_fps:.2f} source_fps={result.source_fps:.2f} "
        f"opencv_threads={opencv_threads}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
