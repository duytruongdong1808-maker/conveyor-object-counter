# Experiments and acceptance protocol

## Current evidence

Three full headless runs were completed for each original clip at code SHA `0ff67b3c6c88799e39c16e1ca9b232fa39613a3c`. Every run returned 6 TP, 0 FP, 0 FN per clip at 0.5-second one-to-one tolerance. Median rates were 42.43 FPS for clip1 and 35.51 FPS for clip2, above the source rates of 29.93 and 29.94 FPS. Checksums, labels, configurations, commands, event rows, profiling and separate MP4 render measurements are in the [2026-11-20 report](real-footage-results-2026-11-20.md).

The earlier `d250b50` benchmark at `523d5ca` is preserved in the [2026-11-18 report](real-footage-results-2026-11-18.md) as a historical baseline. A single replay of that commit reproduced clip1 4 TP/0 FP/2 FN and clip2 6 TP/0 FP/0 FN. The Brio 105 hardware rehearsal and local Python 3.11 run remain unverified. The CI workflow specifies Python 3.11; CI was not run because remote authentication is unavailable.

## Real-footage procedure

For each supplied clip:

1. Record the commit SHA, clip filename and SHA-256, OpenCV/Python versions, OS/CPU, frame dimensions, source FPS, duration, selected config and exact command.
2. Confirm the ROI, line coordinate and direction visually against the native-resolution video. Do not resize frames or discard labelled warm-up intervals.
3. Run headlessly three times with distinct output paths. Retain event CSV, annotated video, console summary, and any needed failure frames outside Git; attach or place them in the authorized team artifact location.
4. Evaluate events against `data/labels/clipN.csv` with a 0.5-second one-to-one tolerance. Report TP/FP/FN, precision/recall/F1, count error, and unmatched event times per clip.
5. Report processing FPS for all three runs (median and range), source FPS, resolution/ROI, and Python/OpenCV versions. Separate headless processing from GUI and video writing when making a throughput claim.

Acceptance target: each clip has 6 TP, 0 FP and 0 FN. If this is not met, retain the run evidence, investigate the missed/extra events, and report the measured result without changing the target. Event-level metrics do not replace frame-level detector metrics; those require bounding-box ground truth.

## Synthetic coverage

Run `python -m pytest -q` for deterministic tracker/counter/pipeline checks, and `python scripts/run_synthetic_demo.py --out results/synthetic-demo` for a small generated video through the real pipeline. Synthetic success proves the harness and output contract, not robustness to real lighting, belt texture, object appearance, occlusion, or camera placement.

## Test cases for future footage

- Different carton sizes/colors, cartons close together, moving belt texture, and lighting changes.
- Fast crossing, pause/restart, reverse movement, and detections lost near the line.
- Camera movement/ROI offset and a Brio 105 live run.

These additional cases and the Brio 105 hardware check remain unmeasured; the two supplied clips use the same carton and do not establish broader robustness.
