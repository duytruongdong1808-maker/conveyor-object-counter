# Experiments and acceptance protocol

## Current evidence

The repository has unit and synthetic-video integration tests. No current benchmark has been run on `clip1.mp4` or `clip2.mp4`; neither clip was present in `data/raw_videos`, `data/test_videos`, or the named project resource folders when checked on 2026-11-18. The historical prototype result in [project knowledge](../docs/project_knowledge.md) is retained as history only. Do not report it as a result for the current code.

The Brio 105 was not verified in this environment. `py -3.11` also reported that Python 3.11 is not installed; current local test runs use Python 3.14.3. CI is configured separately and should be checked on the resulting branch/PR.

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

Until those clips/hardware are available, these are unmeasured cases, not passed experiments.
