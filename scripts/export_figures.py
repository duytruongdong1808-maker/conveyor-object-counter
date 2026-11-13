"""Export warmed-up detector stages at requested video times."""

from __future__ import annotations

import argparse
import math
from pathlib import Path

import cv2

from conveyor_counter.camera import open_video_source
from conveyor_counter.detector import ParcelDetector
from conveyor_counter.preprocessing import crop_roi, preprocess_frame
from conveyor_counter.segmentation import clean_mask, detect_parcels, suppress_dark_pixels
from detect_preview import _draw_detections, _draw_roi, _load_config


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True)
    parser.add_argument("--config", required=True)
    parser.add_argument("--times", nargs="+", type=float, required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    if any(not math.isfinite(t) or t < 0 for t in args.times):
        raise ValueError("times must be finite and nonnegative")
    config = _load_config(args.config)
    output = Path(args.out)
    output.mkdir(parents=True, exist_ok=True)
    for requested_time in args.times:
        detector = ParcelDetector(config)
        capture = open_video_source(args.source)
        try:
            fps = capture.get(cv2.CAP_PROP_FPS)
            if not math.isfinite(fps) or fps <= 0:
                raise ValueError("video FPS must be finite and positive")
            target = int(math.floor(requested_time * fps + 0.5))
            for index in range(target + 1):
                ok, frame = capture.read()
                if not ok:
                    raise ValueError(f"requested time {requested_time}s is beyond the video")
                if index < target:
                    detector.process(frame)
            # Apply the background exactly once to the target frame, preserving
            # the raw stage before dark-pixel suppression and morphology.
            cropped, offset = crop_roi(frame, detector.roi)
            gray = preprocess_frame(cropped, detector.gaussian_kernel)
            raw = detector.background.apply(gray)
            mask = clean_mask(suppress_dark_pixels(raw, cropped, detector.min_value),
                              detector.morphology_kernel)
            detections = detect_parcels(mask, min_area=detector.min_area,
                                        max_area=detector.max_area, roi_offset=offset)
            annotated = frame.copy()
            _draw_roi(annotated, detector.roi)
            _draw_detections(annotated, detections)
            stages = (frame, gray, raw, mask, annotated)
            names = ("1_input", "2_gray", "3_foreground_raw", "4_mask_clean", "5_detections")
            for name, stage in zip(names, stages):
                path = output / f"{Path(args.source).stem}_{requested_time}s_{name}.png"
                if not cv2.imwrite(str(path), stage):
                    raise RuntimeError(f"Could not write figure: {path}")
                print(path)
        finally:
            capture.release()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
