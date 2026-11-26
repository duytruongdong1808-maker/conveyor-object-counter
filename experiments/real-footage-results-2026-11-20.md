# Real-footage acceptance report — 2026-11-20

## Measured revision and inputs

The current full-footage measurements use code SHA `0ff67b3c6c88799e39c16e1ca9b232fa39613a3c` on the assigned TCA-7 branch. The branch preserves the required starting SHA `437a809a2450e736ec1a596eb59a9b3d38688e33`; the performance commits were added on top without switching branches. The older benchmark was measured at `d250b50` and recorded at `523d5ca`.

| Clip | SHA-256 | Frames | Size | Source FPS | Duration | ROI | Foreground warm-up |
| --- | --- | ---: | --- | ---: | ---: | --- | ---: |
| `clip1.mp4` | `AFCDECCF36C09F46B519E9F1B84B48F9B24BF75C997D854C2ABDE6504F90A466` | 736 | 1920×1080 | 29.9263 | 24.594 s | `x=0,y=110,w=1875,h=825` | 1 frame |
| `clip2.mp4` | `5934EF5A489E65012383E60D1BF4A325160E06D37AB9E219836423967F440457` | 913 | 1920×1080 | 29.9363 | 30.498 s | `x=0,y=185,w=1890,h=780` | 45 frames |

Both configs use the native-resolution vertical line `x=960`, direction `right`, and 10 px hysteresis. Config SHA-256: clip1 `47592168FC0BB11DB7649DB8E486BED94ADEBD90D7C9E1793EF10E40B12D5292`; clip2 `3E4DC4DE1421145F36A94922060E8A6453BF9AB63ED59ABED0F2E4A0F8F034DE`. Labels use `time_s,note`, six crossings per clip. Evaluation uses one-to-one event matching with an inclusive 0.5 s tolerance.

Runtime: Windows 11 build 26300, AMD Ryzen 9 6900HS, 16 logical processors, Python 3.14.3 (`C:\Python314\python.exe`), OpenCV 4.13.0, NumPy 2.4.6. Python 3.11 is not installed in this runtime.

## Baseline replay at `d250b50`

I extracted the historical commit into a temporary directory, leaving the assigned branch HEAD unchanged, then ran each original clip once with its original config and labels. The replay matched the saved `523d5ca` report: clip1 **4 TP / 0 FP / 2 FN**, 4/6 total at 7.96 FPS; clip2 **6 TP / 0 FP / 0 FN**, 6/6 at 9.09 FPS. The report at `523d5ca` records the prior three-run medians: 9.23 FPS for clip1 and 10.13 FPS for clip2.

The clip1 baseline config used `init_frames: 150`. The labels at 0.6015 s and 4.4442 s fall at source frames 18 and 133, when the detector still returned empty foreground masks. An earlier `init_frames: 1` trial with global relearning enabled produced 4 TP / 3 FP / 2 FN. The accepted clip1 config now seeds from frame 0, detects causally from the next observed frame, and disables the global mask-fraction reset (`relearn_fraction: null`). It does not inspect future frames.

The replay used the same source hashes, labels, native ROIs, x=960/right line and 0.5 s tolerance as the prior benchmark. Baseline config SHA-256: clip1 `FE8F3152EA236F52354ABA28DA9490D3F22A48401CF20F78B78CF90757C90197`; clip2 `3E4DC4DE1421145F36A94922060E8A6453BF9AB63ED59ABED0F2E4A0F8F034DE`.

## Final headless accuracy and speed

Each CLI run processed the complete source clip with display and video output disabled. Each run wrote a separate event CSV. Rates below are the CLI mean processing FPS for each complete run.

| Clip | Run 1 FPS | Run 2 FPS | Run 3 FPS | Median (range) | Events in every run | Precision / recall / F1 | Source FPS |
| --- | ---: | ---: | ---: | --- | --- | --- | ---: |
| clip1 | 41.01 | 42.43 | 43.15 | 42.43 (41.01–43.15) | 6 | 1.000 / 1.000 / 1.000 | 29.93 |
| clip2 | 51.31 | 33.79 | 35.51 | 35.51 (33.79–51.31) | 6 | 1.000 / 1.000 / 1.000 | 29.94 |

All six runs returned **6 TP, 0 FP, 0 FN** per clip. Each paired clip1+clip2 run returns **12 TP, 0 FP, 0 FN** with count error 0. Both per-clip headless medians exceed the source FPS. Clip1’s two previously missed labels now match at 0.5 s tolerance.

The three run CSVs are identical per clip. SHA-256: clip1 `BC084F90D0070C1364CDFFAB7E026A998A7FC896567AE16FEB15523F55066CE9`; clip2 `CA05935726D5AA7B15110C1227B5C045231B71F094D72F105867CA6D408E9B10`.

Run 1 event rows (`frame,time_s,track_id`) are reproducible across all three runs for each clip:

| Clip | Source frame and predicted time (s) | Matched label time (s) | Difference (s) |
| --- | --- | --- | --- |
| clip1 | 12 / 0.401 | 0.6015 | −0.2005 |
| clip1 | 128 / 4.277 | 4.4442 | −0.1672 |
| clip1 | 258 / 8.621 | 8.7882 | −0.1672 |
| clip1 | 390 / 13.032 | 13.0988 | −0.0668 |
| clip1 | 504 / 16.841 | 17.0084 | −0.1674 |
| clip1 | 621 / 20.751 | 20.9180 | −0.1670 |
| clip2 | 115 / 3.841 | 3.8415 | −0.0005 |
| clip2 | 260 / 8.685 | 8.7185 | −0.0335 |
| clip2 | 398 / 13.295 | 13.2949 | +0.0001 |
| clip2 | 556 / 18.573 | 18.5728 | +0.0002 |
| clip2 | 698 / 23.316 | 23.3162 | −0.0002 |
| clip2 | 836 / 27.926 | 27.9260 | 0.0000 |

The clip1 event IDs are `2, 12, 30, 48, 62, 90`; IDs identify short-lived tracks and can grow when detections fragment. The count records eligible directional crossings by track. The tracker uses a centroid distance gate of 80 px and retains missing tracks for at most 8 frames. A carton manually repositioned within one running session can receive a new ID; if that new track crosses rightward, it can create another event. Persistent physical-carton deduplication would require re-identification or an explicit operator reset workflow. The approved acceptance scope is crossing counts by track within one session.

## Profile and optimization

Full-clip profiling used 8 OpenCV threads and no MP4 output for the headless profile. The main detector/foreground time is the dominant CPU stage; tracker and counter time is small.

| Clip | Pipeline FPS | Decode/read | Foreground and detection | Tracking + counting |
| --- | ---: | ---: | ---: | ---: |
| clip1 | 35.06 | 5.17 ms/frame | 22.75 ms/frame | 0.05 ms/frame |
| clip2 | 34.81 | 5.26 ms/frame | 22.87 ms/frame | 0.04 ms/frame |

The detector substage profile isolates crop, preprocessing, background application, dark-pixel suppression, mask cleanup, connected components, and detection construction. A 300-frame thread sweep showed 16 threads at 25.53 FPS, 8 threads at 29.77 FPS, and 4 threads at 26.19 FPS; production caps OpenCV at 8 threads. Detector hot paths now use OpenCV max/threshold operations and avoid duplicate mask normalization. Replacing NumPy clip/round/cast with `cv2.convertScaleAbs` measured 0.139 s versus 0.015 s over 25 conversions of an 825×1875 ROI; output bytes were identical.

MP4 rendering was profiled separately. The video files decode as 1920×1080 at the source FPS and contain every source frame.

| Clip | Render FPS | Overlay | MP4 encode/write | Output bytes | Output SHA-256 |
| --- | ---: | ---: | ---: | ---: | --- |
| clip1 | 15.19 | 5.79 ms/frame | 28.18 ms/frame | 52,376,138 | `1639B01415EB8F6E46F13760E94EF9D32D1BD148623ECA662C61F185944D4F9E` |
| clip2 | 15.70 | 4.69 ms/frame | 27.59 ms/frame | 56,104,295 | `A297F1DCC422FAEF4C1A19A76E949A96A219B51EA33012EC629992C352DD5B30` |

Rendered event frames were inspected. The native-size overlay shows the x=960 line, clip ROI, boxes, track IDs, direction, FPS, and incremented total. Profile render speed includes MP4 writing and is separate from the headless acceptance rates.

## Session and direction checks

The full suite passed **133 tests** on Python 3.14.3. A focused run of tracker, counter, and pipeline tests passed **54 tests**, covering reverse movement, hysteresis near the line, track lifecycle, and session reset.

Two additional sequential clip2 CLI sessions each counted six events and produced separate CSV files. Their SHA-256 values are both `CA05935726D5AA7B15110C1227B5C045231B71F094D72F105867CA6D408E9B10`; each process began with a new tracker/counter and a clean output file.

## Commands

Run from the repository root in PowerShell:

```powershell
$env:PYTHONPATH = Join-Path (Get-Location) "src"
$clipRoot = "C:\Projects\Assignment Com-Vision\conveyor-object-counter"
python -m conveyor_counter.main --source (Join-Path $clipRoot "clip1.mp4") --config .\config\clip1.yaml --no-display --events .\results\clip1_run1.csv
python scripts/evaluate_counts.py --events .\results\clip1_run1.csv --truth .\data\labels\clip1.csv --tolerance 0.5
python scripts/profile_pipeline.py --source (Join-Path $clipRoot "clip1.mp4") --config .\config\clip1.yaml --events .\results\clip1_profile.csv --opencv-threads 8
python scripts/profile_pipeline.py --source (Join-Path $clipRoot "clip1.mp4") --config .\config\clip1.yaml --events .\results\clip1_render.csv --save-video .\results\clip1_annotated.mp4 --opencv-threads 8
```

Repeat the CLI and evaluation commands for clip2 and use a distinct events path for each run. The original clips remain outside Git.

## Remaining acceptance boundaries

- The target passed on both supplied clips. They show the same carton and do not establish robustness across carton types, lighting, occlusion, or camera movement.
- Logitech Brio 105 hardware rehearsal remains unverified. `docs/demo_checklist.md` now gives a concrete camera scenario and acceptance checks.
- Python 3.11 is absent; `py -3.11 --version` reported no suitable runtime. The repository CI workflow specifies Python 3.11, but CI was not run because GitHub CLI is absent and remote access failed with `SEC_E_NO_CREDENTIALS`.
- An editable slide deck remains unavailable: the Spaces connector returned `page_age_restricted`, Node REPL failed to initialize its kernel assets, and local `@oai/artifact-tool` is not installed. The rehearsal script contains current results and slide-ready content.
- `git ls-remote origin HEAD` failed with `SEC_E_NO_CREDENTIALS`; no push or PR could be created. The verified code and documentation commits remain on the assigned branch for Leader review.
