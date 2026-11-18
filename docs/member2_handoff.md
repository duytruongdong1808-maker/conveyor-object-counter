# Member 2 implementation handoff

This report separates code/test evidence from work that requires the original footage, demonstration hardware, or final review. It does not update the external task spreadsheet.

## Task coverage

| Task | Status | Evidence or remaining dependency |
| --- | --- | --- |
| W1-04 | Done | Detector returns detections in full-frame coordinates with an ROI-sized mask; pipeline consumes the detections tuple. Member 1 ROI tests and pipeline integration tests cover the contract. |
| W1-05 | Done | Pipeline tests inject synthetic video through the detector without a camera. |
| W2-03 | Done | Greedy one-to-one centroid association preserves IDs; unit tests cover order changes and ties. |
| W2-04 | Done | Distance gate and reverse movement are tested, including `940 → 975 → 945`. |
| W2-05 | Done | Tests cover new, persistent, competing, missing and expired tracks. |
| W3-04 | Done | Tests cover reacquisition inside the missing-frame limit and new IDs after expiry. |
| W3-05 | Partial | Direction and hysteresis rules are implemented; both clip configs use vertical x=960/right. Visual confirmation against real footage is pending. |
| W4-03 | Done | Each pipeline call creates a fresh tracker/counter and replaces the event CSV; a two-run test verifies session isolation. There is no live count reset control. |
| W4-04 | Done | Overlay draws full-frame boxes, IDs, ROI, line, total and FPS; visualization and saved-video tests cover output. |
| W4-05 | Done | Event schema is `frame,time_s,track_id`; frame index is zero-based and time is derived from source FPS. CSV header, rows and label evaluation are tested. |
| W5-04 | Blocked | The two original clips are absent. Real clip CSVs, per-clip TP/FP/FN, annotated videos and failure analysis cannot be produced yet. |
| W5-05 | Partial | Synthetic tests cover pause, frame limiting, reverse motion and separate runs. Three-run throughput and fast/reverse tests on real cartons require the clips and demo machine. |
| W6-03 | Done | Architecture and algorithm docs describe pipeline, parameters, metrics, coordinate conventions and limits. |
| W6-04 | Done | README documents install/run/evaluate commands; the synthetic demo is a reproducible one-command pipeline example. |
| W6-05 | Partial | Speaker script and rehearsal checklist are included. An editable slide file is pending because the required Artifact Tool runtime is unavailable; real-footage rehearsal and Reviewer conclusion also remain pending. |

## Test and environment record

The scaffold baseline was **5 passed** on Python 3.14.3. After integration, the full suite passed **129 tests** on Python 3.14.3. Python 3.11 was not installed in this runtime (`py -3.11 --version` reported no suitable runtime); CI's configured Python 3.11 run has not been observed here.

`python scripts/run_synthetic_demo.py --out results/synthetic-demo` generates a 160×120, 20 FPS synthetic input with two moving rectangles and processes it through the normal headless pipeline. Its JSON report captures the commit, media/config checksums, versions, command, and event rows. This verifies the harness/output path only; it does not count real cartons or establish target FPS.

## Acceptance evidence still needed

- Original `clip1.mp4` and `clip2.mp4`, or a group location accessible to the runtime, plus the accepted rubric if it specifies additional metrics.
- Visual verification of each clip's ROI, line placement and direction, followed by three full headless runs per clip and event evaluation at 0.5 seconds.
- Processing-FPS measurements with machine, versions, frame size and ROI recorded; separate output/display costs from headless processing.
- Logitech Brio 105 test on the presentation machine.
- Final independent review on the delivered SHA, live rehearsal and reviewer conclusion.
