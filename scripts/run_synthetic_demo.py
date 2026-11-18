"""Generate and process a small two-parcel video through the CLI pipeline."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys

import cv2
import numpy as np
import yaml


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def make_video(path: Path) -> None:
    width, height, fps, frame_count = 160, 120, 20, 45
    writer = cv2.VideoWriter(
        str(path), cv2.VideoWriter_fourcc(*"mp4v"), fps, (width, height)
    )
    if not writer.isOpened():
        raise RuntimeError(f"Could not create synthetic video: {path}")
    try:
        for index in range(frame_count):
            frame = np.zeros((height, width, 3), dtype=np.uint8)
            if index >= 5:
                x = 5 + 3 * (index - 5)
                cv2.rectangle(frame, (x, 25), (x + 16, 40), (255, 255, 255), -1)
                cv2.rectangle(frame, (x, 75), (x + 16, 90), (255, 255, 255), -1)
            writer.write(frame)
    finally:
        writer.release()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("results/synthetic-demo"))
    args = parser.parse_args(argv)

    root = Path(__file__).resolve().parents[1]
    output = args.out.expanduser().resolve()
    output.mkdir(parents=True, exist_ok=True)
    source = output / "synthetic_input.mp4"
    annotated = output / "annotated.mp4"
    events_csv = output / "events.csv"
    config_path = output / "config.yaml"
    summary_path = output / "summary.json"
    make_video(source)

    config = {
        "video": {"display": False},
        "roi": {"x": 0, "y": 0, "width": 160, "height": 120},
        "preprocessing": {"gaussian_kernel": 0},
        "foreground": {"method": "background_difference", "init_frames": 5,
                       "threshold": 30, "learning_rate": 0},
        "segmentation": {"morphology_kernel": 0, "min_area": 100,
                         "max_area": 600, "min_value": 0},
        "tracking": {"max_match_distance": 18, "max_missing_frames": 2},
        "counting": {"line_position": 80, "direction": "right", "hysteresis_px": 3},
        "output": {"save_video": False},
    }
    config_path.write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")

    command = [
        sys.executable, "-m", "conveyor_counter.main",
        "--source", str(source), "--config", str(config_path), "--no-display",
        "--events", str(events_csv), "--save", str(annotated),
    ]
    env = os.environ.copy()
    env["PYTHONPATH"] = os.pathsep.join(
        value for value in (str(root / "src"), env.get("PYTHONPATH", "")) if value
    )
    completed = subprocess.run(
        command, cwd=root, env=env, check=True, capture_output=True, text=True
    )
    print(completed.stdout.strip())

    with events_csv.open(newline="", encoding="utf-8") as stream:
        event_rows = list(csv.DictReader(stream))
    if len(event_rows) != 2:
        raise RuntimeError(f"Expected 2 synthetic crossings, got {len(event_rows)}")
    rendered = cv2.VideoCapture(str(annotated))
    try:
        if not rendered.isOpened():
            raise RuntimeError(f"Could not open annotated output: {annotated}")
        ok, first_frame = rendered.read()
        if not ok or first_frame.shape[:2] != (120, 160):
            raise RuntimeError("Annotated output has no readable frame at the source size")
    finally:
        rendered.release()

    commit = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=root, check=True,
        capture_output=True, text=True,
    ).stdout.strip()
    capture = cv2.VideoCapture(str(source))
    try:
        source_fps = float(capture.get(cv2.CAP_PROP_FPS))
        frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
        dimensions = [int(capture.get(cv2.CAP_PROP_FRAME_WIDTH)),
                      int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT))]
    finally:
        capture.release()

    summary = {
        "kind": "synthetic_pipeline_demo",
        "git_commit": commit,
        "python": platform.python_version(),
        "opencv": cv2.__version__,
        "numpy": np.__version__,
        "platform": platform.platform(),
        "command": command,
        "source": {
            "file": source.name,
            "sha256": sha256(source),
            "frames": frame_count,
            "fps": source_fps,
            "dimensions": dimensions,
        },
        "config": {"file": config_path.name, "sha256": sha256(config_path)},
        "output": {
            "annotated_video": annotated.name,
            "annotated_video_sha256": sha256(annotated),
            "events_csv": events_csv.name,
            "event_count": len(event_rows),
            "events": event_rows,
        },
        "note": "Synthetic wiring check only; not a real-footage accuracy or speed result.",
    }
    summary_path.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"synthetic_events={len(event_rows)} summary={summary_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
