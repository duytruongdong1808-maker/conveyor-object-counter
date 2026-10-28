# Conveyor Object Counter

**Automated Object Counting on Conveyor Belts Using Digital Image Processing**

A university Computer Vision project developed by two team members over six weeks. **This repository is a skeleton only.** Image segmentation, tracking, and counting are not implemented yet.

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

**Important:** This first commit contains interfaces and smoke tests only. Running the CLI without \`--help\` displays a message that the pipeline has not been implemented yet. It does not process a camera/video stream.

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

**Status:** Scaffold complete; algorithm implementation is pending.
