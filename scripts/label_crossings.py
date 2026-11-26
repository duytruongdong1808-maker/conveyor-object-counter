"""Manually record box crossings while watching a video."""

from __future__ import annotations

import argparse
import time

import cv2

from conveyor_counter.camera import open_video_source
from conveyor_counter.evaluation import CrossingLabels, write_ground_truth


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True)
    parser.add_argument("--out", required=True)
    line = parser.add_mutually_exclusive_group()
    line.add_argument("--line-x", type=int)
    line.add_argument("--line-y", type=int)
    args = parser.parse_args(argv)
    print("SPACE: record crossing | u: undo | p: pause/resume | ,/.: step back/forward paused | q: save and quit")
    capture = open_video_source(args.source)
    window = "Label crossings"
    try:
        labels = CrossingLabels(capture.get(cv2.CAP_PROP_FPS))
        ok, frame = capture.read()
        if not ok:
            raise ValueError("video contains no readable frames")
        index = 0
        paused = False
        while True:
            start = time.perf_counter()
            display = frame.copy()
            height, width = display.shape[:2]
            if args.line_x is not None:
                cv2.line(display, (args.line_x, 0), (args.line_x, height - 1), (0, 255, 255), 2)
            if args.line_y is not None:
                cv2.line(display, (0, args.line_y), (width - 1, args.line_y), (0, 255, 255), 2)
            scale = min(1.0, 1280 / width)
            display = cv2.resize(display, (round(width * scale), round(height * scale)))
            cv2.putText(display, f"{index / labels.fps:.3f}s | crossings: {len(labels.times)}"
                        + (" | paused" if paused else ""), (12, 28),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            cv2.imshow(window, display)
            delay = 30 if paused else max(1, round(1000 * (1 / labels.fps - (time.perf_counter() - start))))
            key = cv2.waitKey(delay) & 0xFF
            if key == ord("q") or cv2.getWindowProperty(window, cv2.WND_PROP_VISIBLE) < 1:
                break
            if key == ord(" "):
                labels.record(index)
            elif key == ord("u"):
                labels.undo()
            elif key == ord("p"):
                paused = not paused
            if paused:
                if key not in (ord(","), ord(".")):
                    continue
                target = labels.step(index, -1 if key == ord(",") else 1)
                capture.set(cv2.CAP_PROP_POS_FRAMES, target)
            else:
                target = index + 1
            ok, next_frame = capture.read()
            if ok:
                frame, index = next_frame, target
            else:
                paused = True
                capture.set(cv2.CAP_PROP_POS_FRAMES, index + 1)
        write_ground_truth(args.out, labels.times)
        print(f"Saved {len(labels.times)} crossings to {args.out}")
    finally:
        capture.release()
        cv2.destroyAllWindows()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
