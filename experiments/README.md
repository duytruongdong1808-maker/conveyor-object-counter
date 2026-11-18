# Experiments and acceptance protocol

## Current evidence

Three full headless runs were completed for each original clip on 2026-11-18. Current metrics, source/config checksums, commands, events and the clip1 miss investigation are in the [real-footage report](real-footage-results-2026-11-18.md) and attached to TCA-7. Clip1 returned 4 TP, 0 FP, 2 FN in every run; clip2 returned 6 TP, 0 FP, 0 FN. The target is not met because clip1 misses two early labels. The historical prototype result in [project knowledge](../docs/project_knowledge.md) remains history only.

Median headless processing rates were 9.23 FPS for clip1 and 10.13 FPS for clip2, below the source rates of 29.93 and 29.94 FPS. The Brio 105 was not verified. `py -3.11` reported that Python 3.11 is not installed; local tests used Python 3.14.3. CI is configured separately and has not been observed here.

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
