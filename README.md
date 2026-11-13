# Conveyor Object Counter

**Automated Object Counting on Conveyor Belts Using Digital Image Processing**

A university Computer Vision project developed by two team members over six weeks. Parcel detection (Member 1) is implemented; tracking, counting and the end-to-end pipeline (Member 2) are still stubs.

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

Preview detection on the two recorded clips (copy them to `data/raw_videos/` first):

~~~bash
python scripts/detect_preview.py --source data/raw_videos/clip1.mp4 --config config/clip1.yaml
python scripts/detect_preview.py --source data/raw_videos/clip2.mp4 --config config/clip2.yaml
~~~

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

**Status:** Detection, evaluation tools and ground-truth labels (`data/labels/`) are done. Centroid tracking, line counting, overlay and the end-to-end pipeline are pending (Member 2). In the recorded clips the belt moves left to right, so counting needs a vertical line; the labels were taken at x = 960.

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
