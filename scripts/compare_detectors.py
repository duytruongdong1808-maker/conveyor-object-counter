"""Compare foreground methods over an entire video without a display."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
import time

from conveyor_counter.camera import open_video_source
from conveyor_counter.detector import ParcelDetector
from detect_preview import _load_config


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True)
    parser.add_argument("--config", required=True)
    parser.add_argument("--methods", nargs="+", choices=("median", "mog2", "background_difference"),
                        default=["median", "mog2"])
    parser.add_argument("--csv", metavar="OUT")
    args = parser.parse_args(argv)
    config = _load_config(args.config)
    rows = []
    for method in args.methods:
        detector = ParcelDetector(config, method_override=method)
        capture = open_video_source(args.source)
        frames = total = zero = one = multiple = 0
        elapsed = 0.0
        try:
            while True:
                ok, frame = capture.read()
                if not ok:
                    break
                start = time.perf_counter()
                detections, _ = detector.process(frame)
                elapsed += time.perf_counter() - start
                count = len(detections)
                frames += 1
                total += count
                zero += count == 0
                one += count == 1
                multiple += count >= 2
        finally:
            capture.release()
        rows.append(dict(method=method, frames=frames, zero=zero, one=one, two_or_more=multiple,
                         mean_detections=total / frames if frames else 0.0,
                         processing_fps=frames / elapsed if elapsed else 0.0))
    print("method  frames  zero  one  two_or_more  mean_detections  processing_fps")
    for row in rows:
        print("  ".join(f"{value:.4f}" if isinstance(value, float) else str(value)
                         for value in row.values()))
    if args.csv:
        path = Path(args.csv)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
