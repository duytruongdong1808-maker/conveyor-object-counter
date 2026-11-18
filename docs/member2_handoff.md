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
| W3-05 | Done | Direction and hysteresis rules are implemented; both clips were visually inspected with the configured vertical x=960/right line and native-frame overlay. |
| W4-03 | Done | Each pipeline call creates a fresh tracker/counter and replaces the event CSV; a two-run test verifies session isolation. There is no live count reset control. |
| W4-04 | Done | Overlay draws full-frame boxes, IDs, ROI, line, total and FPS; visualization and saved-video tests cover output. |
| W4-05 | Done | Event schema is `frame,time_s,track_id`; frame index is zero-based and time is derived from source FPS. CSV header, rows and label evaluation are tested. |
| W5-04 | Partial | Three headless runs per clip, event CSVs, annotated outputs and metrics are attached to TCA-7. Clip2 meets 6/6; clip1 is 4/6 (2 FN), so the accepted target is not met. The two early clip1 masks are empty during the configured 150-frame warm-up. |
| W5-05 | Partial | Synthetic tests cover pause, frame limiting, reverse movement and new sessions. Real headless medians are 9.23 FPS on clip1 and 10.13 FPS on clip2, below the respective ~29.93/29.94 FPS source rates. |
| W6-03 | Done | Architecture and algorithm docs describe pipeline, parameters, metrics, coordinate conventions and limits. |
| W6-04 | Done | README documents install/run/evaluate commands; the synthetic demo is a reproducible one-command pipeline example. |
| W6-05 | Partial | Speaker script and rehearsal checklist are included. An editable slide file is pending because the required Artifact Tool runtime is unavailable; real-footage rehearsal and Reviewer conclusion also remain pending. |

## Test and environment record

The scaffold baseline was **5 passed** on Python 3.14.3. After integration, the full suite passed **129 tests** on Python 3.14.3. Python 3.11 was not installed in this runtime (`py -3.11 --version` reported no suitable runtime); CI's configured Python 3.11 run has not been observed here.

`python scripts/run_synthetic_demo.py --out results/synthetic-demo` generates a 160×120, 20 FPS synthetic input with two moving rectangles and processes it through the normal headless pipeline. Its JSON report captures the commit, media/config checksums, versions, command, and event rows. This verifies the harness/output path only; it does not count real cartons or establish target FPS.

## Acceptance evidence still needed

- Decide whether to accept clip1's measured 4/6 result or authorize further algorithm scope; the one-frame warm-up trial added three FP and was not adopted.
- Address the measured speed gap; current headless throughput is below source FPS on both clips.
- Logitech Brio 105 test on the presentation machine.
- Editable slide file remains pending because the required Artifact Tool runtime was unavailable. Speaker script and checklist are included.
- Open a PR after Git push credentials become available; GitHub CLI is absent and the remote refused `git ls-remote` for lack of credentials.
- Final independent review on the delivered SHA, live rehearsal and reviewer conclusion.
