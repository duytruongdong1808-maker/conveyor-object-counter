# Conveyor Object Counter

**Automated Object Counting on Conveyor Belts Using Digital Image Processing**

This project detects parcels in video, assigns short-lived centroid tracks, and counts each track once when it crosses a configured virtual line in the selected direction. It uses classical image processing with Python, OpenCV, NumPy, and PyYAML.

## Scope and ownership

- **Member 1:** camera/video input, preprocessing, foreground detection, segmentation, and parcel detections.
- **Member 2:** centroid tracking, directional line counting, overlay, event CSV, evaluation, and demo workflow.
- **Out of scope:** YOLO, ROS 2, AGV control, and a web interface.

See [team responsibilities](docs/team_responsibilities.md), [project knowledge](docs/project_knowledge.md), and [the approved completion plan](docs/member2_completion_plan.md).

## Setup

Python 3.11 or newer is required. From the repository root:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m conveyor_counter.main --help
python -m pytest -q
```

On macOS/Linux, activate with `source .venv/bin/activate`.

## Run a video or camera

The config selects detector, ROI, tracker, line, and output settings. A command line source overrides `video.source` in the config. For a saved clip, use headless mode in CI or when no display is available:

```powershell
python -m conveyor_counter.main --source data/raw_videos/clip1.mp4 --config config/clip1.yaml --no-display --events results/clip1_events.csv --save results/clip1_annotated.mp4
python scripts/evaluate_counts.py --events results/clip1_events.csv --truth data/labels/clip1.csv --tolerance 0.5
```

Use `--source 0` for webcam index 0. Interactive display keys are `q` to quit, `p` to pause/resume, and `b` to reset the detector background model. Starting a new process creates a fresh tracker and counter and overwrites its event CSV.

The event CSV header is `frame,time_s,track_id`. `frame` is the zero-based source frame index; `time_s` is that index divided by the source FPS (30 FPS fallback when capture reports an invalid value). Timestamps therefore follow source media time, not processing wall time. The optional annotated video keeps the input frame dimensions; frames are not resized because ROI and line positions use native-frame coordinates.

For `direction: left` or `right`, `line_position` is an x coordinate. For `up` or `down`, it is a y coordinate. The clip configs use the handoff baseline of a vertical line at x=960 and movement to the right. Confirm that placement visually against the original footage before using it for an acceptance benchmark.

## Synthetic demo

Generate a short, reproducible two-parcel video and run it through the real CLI pipeline:

```powershell
python scripts/run_synthetic_demo.py --out results/synthetic-demo
```

The output directory contains the generated input, annotated output, config, event CSV, and run summary. This demonstrates wiring and output format; it is not evidence of accuracy or performance on the original footage.

## Real-video evaluation status

Ground-truth crossing labels are in `data/labels/clip1.csv` and `data/labels/clip2.csv` (six events per clip). The originals were subsequently found in the authorized project resource and processed three times each at code SHA `d250b50`. Clip1 measured 4 TP, 0 FP, 2 FN per run; clip2 measured 6 TP, 0 FP, 0 FN. The approved target is 6 TP, 0 FP, 0 FN per clip with one-to-one event matching at a 0.5-second tolerance, so acceptance is not yet met. Median headless rates were 9.23 FPS (clip1) and 10.13 FPS (clip2), below the ~29.9 FPS source rates. See the [real-footage report](experiments/real-footage-results-2026-11-18.md) for checksums, run details, metrics and miss investigation. Historical prototype scores in the handoff are not current results.

The Logitech Brio 105 was not available for verified hardware testing. Follow the [demo checklist](docs/demo_checklist.md) to verify a camera locally. Python 3.11 was unavailable in the benchmark runtime; local tests used Python 3.14.3. Event labels support counting metrics; frame-level detection precision/recall requires separate bounding-box annotations.

## Project files

```text
config/                 # Default and per-clip YAML parameters
data/labels/            # Ground-truth crossing times
docs/                   # Architecture, algorithms, project notes, demo and handoff
scripts/                # Detection tools, evaluator, camera probe, synthetic demo
src/conveyor_counter/   # Detector, tracker, counter, pipeline, CLI, visualization
tests/                  # Unit, integration, and synthetic-video checks
experiments/             # Real-footage benchmark protocol and results status
results/                 # Local outputs; ignored by Git
```

See [architecture](docs/architecture.md), [algorithms](docs/algorithms.md), [detection guide](docs/detection_guide.md), [experiments](experiments/README.md), the [Member 2 handoff](docs/member2_handoff.md), and the [presentation script](docs/presentation_script.md).
