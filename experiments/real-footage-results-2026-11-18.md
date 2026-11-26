# Real-footage benchmark — 2026-11-18

Benchmark code revision: `d250b50a0dc90459634e3db57a31f5358784c350`. Full machine-readable run manifest: `results/real-benchmark/acceptance_report.json`; annotated videos and per-run CSVs are attached to TCA-7. The source clips remain outside Git.

## Setup and inputs

| Clip | SHA-256 | Frames | Dimensions | Source FPS | Duration | ROI (native frame) | Warm-up |
| --- | --- | ---: | --- | ---: | ---: | --- | ---: |
| `clip1.mp4` | `AFCDECCF36C09F46B519E9F1B84B48F9B24BF75C997D854C2ABDE6504F90A466` | 736 | 1920×1080 | 29.9263 | 24.594 s | `x=0,y=110,w=1875,h=825` | 150 frames |
| `clip2.mp4` | `5934EF5A489E65012383E60D1BF4A325160E06D37AB9E219836423967F440457` | 913 | 1920×1080 | 29.9363 | 30.498 s | `x=0,y=185,w=1890,h=780` | 45 frames |

Both configs used vertical line `x=960`, direction `right`, and hysteresis 10 px. Config SHA-256: `clip1.yaml` `FE8F3152EA236F52354ABA28DA9490D3F22A48401CF20F78B78CF90757C90197`; `clip2.yaml` `3E4DC4DE1421145F36A94922060E8A6453BF9AB63ED59ABED0F2E4A0F8F034DE`.

Environment: Windows 11 build 26300, AMD64 (processor string: AMD64 Family 25 Model 68), Python 3.14.3, OpenCV 4.13.0, NumPy 2.4.6. Python 3.11 is not installed in this runtime.

## Three headless runs

`mean_fps` is the pipeline's elapsed processing rate with video output and display disabled. All three runs for a clip produced identical event CSV rows.

| Clip | Run 1 FPS | Run 2 FPS | Run 3 FPS | Median (range) | Count | TP | FP | FN | Precision | Recall | F1 | Count error |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| clip1 | 10.48 | 7.12 | 9.23 | 9.23 (7.12–10.48) | 4 | 4 | 0 | 2 | 1.000 | 0.667 | 0.800 | -2 |
| clip2 | 10.13 | 9.99 | 10.38 | 10.13 (9.99–10.38) | 6 | 6 | 0 | 0 | 1.000 | 1.000 | 1.000 | 0 |

Metrics use one-to-one matching with an inclusive 0.5-second tolerance. Across one paired run, results are 10 TP, 0 FP, 2 FN; aggregate precision 1.000, recall 0.833, F1 0.909, count error -2. The target of 6 TP, 0 FP, 0 FN per clip is **not met** because clip1 misses two labels. Headless rates are below source FPS for both clips.

## Events and misses

Clip1 predictions, repeated identically across the three runs: 8.822, 13.199, 17.008, and 20.885 seconds. Matched GT→prediction pairs are 8.788→8.822 (+0.034 s), 13.099→13.199 (+0.100 s), 17.008→17.008 (~0 s), and 20.918→20.885 (-0.033 s). The unmatched labels are 0.6015 s and 4.4442 s. Exported diagnostics at frames 18 and 133 show the carton in the ROI, but the foreground masks are empty and no detection is produced. Both frames fall within the config's 150-frame warm-up. This supports warm-up suppression for these early misses.

A diagnostic trial with `init_frames: 1` produced 7 events at 0.401, 4.411, 5.079, 7.986, 16.975, 20.784, and 21.486 seconds: 4 TP, 3 FP, 2 FN, precision 0.571, recall 0.667, F1 0.615. It matched the two early labels but introduced three extra events and still missed two other labels, so the accepted config was left unchanged. No claim is made that this trial satisfies the accuracy goal.

Clip2 predictions, repeated identically across the three runs: 3.841, 8.685, 13.295, 18.573, 23.316, and 27.926 seconds. All six match their labels within tolerance; absolute timing errors range from approximately 0.000 to 0.034 seconds.

## Annotated output review

One full-size annotated output was rendered per clip. Frames at count events show the vertical line at x=960, the parcel bounding box and ID, and the incremented total. The line is aligned with the supplied clip configs. Clip1 frames at 0.60 s and 4.44 s show `Count: 0` and no track box, consistent with the empty warm-up masks.

Video-writing render rates were 7.45 FPS for clip1 and 7.55 FPS for clip2; these include encoding and are reported separately from the three headless measurements. Output event files are `clip1_run1.csv` through `clip1_run3.csv` and `clip2_run1.csv` through `clip2_run3.csv` in the attached benchmark bundle.

## Commands

From the repository root in PowerShell, set the source tree on the module path so this checkout is used:

```powershell
$env:PYTHONPATH = Join-Path (Get-Location) "src"
$clip1 = "C:\Projects\Assignment Com-Vision\conveyor-object-counter\clip1.mp4"
$clip2 = "C:\Projects\Assignment Com-Vision\conveyor-object-counter\clip2.mp4"
python -m conveyor_counter.main --source $clip1 --config .\config\clip1.yaml --no-display --events .\results\real-benchmark\clip1_run1.csv
python -m conveyor_counter.main --source $clip2 --config .\config\clip2.yaml --no-display --events .\results\real-benchmark\clip2_run1.csv
python .\scripts\evaluate_counts.py --events .\results\real-benchmark\clip1_run1.csv --truth .\data\labels\clip1.csv --tolerance 0.5
python .\scripts\evaluate_counts.py --events .\results\real-benchmark\clip2_run1.csv --truth .\data\labels\clip2.csv --tolerance 0.5
```

Runs 2 and 3 used the same commands with distinct event CSV paths. The annotated outputs were rendered with the same arguments plus `--save .\results\real-benchmark\clipN_annotated.mp4`.

## Remaining acceptance work

The original target remains unmet on clip1; speed is below source FPS. The Brio 105 was not available for a hardware check. The real-video figures are attached to the issue; raw input clips were not copied into Git.
