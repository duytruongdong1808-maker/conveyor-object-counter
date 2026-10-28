"""Probe camera resolutions, frame rates, and automatic camera controls."""

from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path
from typing import Any

import cv2

from conveyor_counter.camera import open_video_source


MODES = ((640, 480), (1280, 720), (1920, 1080))
RESULTS_DIR = Path(__file__).resolve().parents[1] / "results"


def _parse_source(value: str) -> int | str:
    if value.isdigit():
        return int(value)
    return value


def _positive_seconds(value: str) -> float:
    try:
        seconds = float(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("seconds must be a positive number") from exc
    if not math.isfinite(seconds) or seconds <= 0:
        raise argparse.ArgumentTypeError("seconds must be a positive number")
    return seconds


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Probe camera modes and save a snapshot for each resolution."
    )
    parser.add_argument(
        "--source",
        type=_parse_source,
        default=0,
        help="webcam index or prerecorded video path (default: 0)",
    )
    parser.add_argument(
        "--seconds",
        type=_positive_seconds,
        default=3.0,
        help="duration to measure each mode in seconds (default: 3)",
    )
    parser.add_argument(
        "--out",
        type=Path,
        help="optional path for a JSON report",
    )
    return parser


def probe_modes(
    source: int | str, seconds: float, results_dir: Path = RESULTS_DIR
) -> list[dict[str, Any]]:
    """Measure the requested modes, opening and closing a capture for each."""
    results_dir.mkdir(parents=True, exist_ok=True)
    results: list[dict[str, Any]] = []
    auto_properties = (
        ("auto_exposure", cv2.CAP_PROP_AUTO_EXPOSURE),
        ("autofocus", cv2.CAP_PROP_AUTOFOCUS),
        ("auto_white_balance", cv2.CAP_PROP_AUTO_WB),
    )

    for width, height in MODES:
        is_webcam = isinstance(source, int) or (
            isinstance(source, str) and source.isdigit()
        )
        if is_webcam:
            capture = open_video_source(source, width=width, height=height)
        else:
            capture = open_video_source(source)

        try:
            started = time.perf_counter()
            frame_count = 0
            first_frame = None
            while True:
                ok, frame = capture.read()
                if not ok:
                    if first_frame is None:
                        raise RuntimeError(
                            f"No frame was available after requesting {width}x{height}"
                        )
                    break
                frame_count += 1
                if first_frame is None:
                    first_frame = frame
                if time.perf_counter() - started >= seconds:
                    break

            elapsed = time.perf_counter() - started
            actual_shape = tuple(int(dimension) for dimension in first_frame.shape)
            snapshot = results_dir / f"camera_probe_{width}x{height}.jpg"
            if not cv2.imwrite(str(snapshot), first_frame):
                raise RuntimeError(f"Could not write camera snapshot: {snapshot}")

            mode_result: dict[str, Any] = {
                "requested_width": width,
                "requested_height": height,
                "actual_frame_shape": list(actual_shape),
                "timed_fps": frame_count / elapsed if elapsed > 0 else 0.0,
                "reported_fps": float(capture.get(cv2.CAP_PROP_FPS)),
                "auto_controls": {
                    name: float(capture.get(property_id))
                    for name, property_id in auto_properties
                },
                "snapshot": str(snapshot),
            }
            results.append(mode_result)
        finally:
            capture.release()

    return results


def _print_table(results: list[dict[str, Any]]) -> None:
    print(
        f"{'Requested':<12} {'Actual shape':<18} {'Timed FPS':>10} "
        f"{'CAP_PROP_FPS':>13} {'Auto exposure':>14} {'Autofocus':>10} "
        f"{'Auto WB':>9}  Snapshot"
    )
    for result in results:
        width = result["requested_width"]
        height = result["requested_height"]
        controls = result["auto_controls"]
        print(
            f"{width}x{height:<7} "
            f"{str(tuple(result['actual_frame_shape'])):<18} "
            f"{result['timed_fps']:>10.2f} "
            f"{result['reported_fps']:>13.2f} "
            f"{controls['auto_exposure']:>14.2f} "
            f"{controls['autofocus']:>10.2f} "
            f"{controls['auto_white_balance']:>9.2f}  "
            f"{result['snapshot']}"
        )


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        results = probe_modes(args.source, args.seconds)
    except (FileNotFoundError, RuntimeError, ValueError) as exc:
        print(f"probe_camera: error: {exc}", file=sys.stderr)
        return 1

    _print_table(results)
    if args.out is not None:
        report = {
            "source": args.source,
            "seconds_per_mode": args.seconds,
            "modes": results,
        }
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(f"JSON report: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
