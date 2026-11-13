# Conveyor Object Counter

**Automated Object Counting on Conveyor Belts Using Digital Image Processing**

A university Computer Vision project developed by two team members over six weeks. The pipeline detects, tracks, and counts parcels crossing a virtual line using classical image processing.

## Project scope

- **Input:** fixed Logitech Brio 105 USB camera or prerecorded video.
- **Processing:** image acquisition → preprocessing → foreground detection → segmentation → object tracking → directional counting → visualization and evaluation.
- **Stack:** Python 3.11+, OpenCV, NumPy, PyYAML, pytest.
- **Method:** classical image processing; YOLO/ROS 2 and AGV integration are out of scope for the initial project.
- **Goal:** count cardboard boxes crossing a virtual line once each.

## Responsibilities

| Role | Workstream | Modules |
| --- | --- | --- |
| Member 1 | Image Processing & Detection | camera, preprocessing, foreground detection, segmentation |
| Member 2 | Object Tracking & Counting | centroid tracker, line counter, visualization, evaluation |

See [team responsibilities](docs/team_responsibilities.md) and [six-week plan](docs/development_plan.md).

## Setup

~~~bash
git clone https://github.com/duytruongdong1808-maker/conveyor-object-counter.git
cd conveyor-object-counter
python -m venv .venv

# Activate:
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate

python -m pip install -e ".[dev]"
python -m conveyor_counter.main --help
python -m pytest
~~~

Run the two clips with their tuned configurations (adjust source paths to your local files):

~~~bash
python -m conveyor_counter.main --source data/raw_videos/clip1.mp4 --config config/clip1.yaml --no-display --events results/clip1_events.csv
python -m conveyor_counter.main --source data/raw_videos/clip2.mp4 --config config/clip2.yaml --no-display --events results/clip2_events.csv --save results/clip2_annotated.mp4
~~~

Omit `--no-display` for the preview: `q` quits, `p` pauses/resumes, `b` resets the background model, and `r` resets the counter and tracker. Recorded CSV events remain session history after a reset. Use `--source 0` for a webcam, `--method` to override the foreground method, or `--max-frames N` to limit processing. Counting positions use full-frame pixels: y for up/down, x for left/right. CSV rows contain `frame,time_s,track_id` with zero-based frame indices and times in seconds.

## Project layout

~~~text
config/             # Tunable parameters (YAML)
data/               # Sample video directories (large media excluded from Git)
docs/               # Design, algorithms, team plan
src/conveyor_counter/  # Python package and module skeletons
tests/              # Smoke/contract tests; algorithm tests are pending
experiments/        # Future benchmark protocols
results/            # Local outputs (excluded from Git)
.github/            # Continuous integration and pull request template
~~~

## References

1. Gonzalez & Woods, *Digital Image Processing*, 2nd ed. — background subtraction, thresholding, morphology, and motion segmentation.
2. Szeliski, *Computer Vision: Algorithms and Applications*, 2nd ed. — §3.3.3 Binary Image Processing, §7.1.5 Feature Tracking, §7.2.2 Contour Detection, §9.4.4 Video Object Tracking.

## Project management

[Progress tracker (Google Sheets)](https://docs.google.com/spreadsheets/d/1YjWrF7fCVfgK75XMIzy0ed0rayZ5-AJH5Z46qGVrZZY/edit)

**Status:** Detection, centroid tracking, directional line counting, annotated video, and event CSV export are implemented. Evaluation tools are described below; ground-truth labels must be recorded by hand.

## Evaluation tools

Run with the package installed, or set `$env:PYTHONPATH = "src"` in PowerShell.
Ground truth uses `time_s,note` (one crossing per row); event CSVs use
`frame,time_s,track_id`. A human must watch and label each clip.

```powershell
python scripts/label_crossings.py --source data/raw_videos/clip2.mp4 --out data/labels/clip2.csv --line-x 960
python scripts/evaluate_counts.py --events results/events.csv --truth data/labels/clip2.csv --tolerance 0.5
python scripts/compare_detectors.py --source data/raw_videos/clip2.mp4 --config config/clip2.yaml --methods median mog2 --csv results/comparison.csv
python scripts/export_figures.py --source data/raw_videos/clip2.mp4 --config config/clip2.yaml --times 4.4 13.0 --out results/figures
```

Labelling keys: SPACE records the displayed time, `u` undoes the last record,
`p` pauses/resumes, `,`/`.` step backward/forward while paused, and `q` saves
and quits. At video end the last frame stays paused for review. Lines use native
frame coordinates. Labels are saved in time order.

Matching maximises one-to-one matches within the inclusive tolerance; it does
not minimise timing error. Comparison FPS is total frames divided by detector
processing time (excluding video decoding). Figures use the nearest frame to
each requested time, replaying from frame zero for each time; gray/raw/clean
stages are ROI-sized, and the final image has full-frame ROI and detection boxes.
