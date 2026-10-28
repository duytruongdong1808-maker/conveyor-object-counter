# Team Responsibilities

## Member 1 — Image Processing & Object Detection

Owns \`camera.py\`, \`preprocessing.py\`, \`foreground_detection.py\`, and \`segmentation.py\`.

Deliverable: consistent \`list[Detection]\` per frame with one detection per isolated parcel. Write unit tests using synthetic frames; log false detections, noise and parameter choices.

## Member 2 — Object Tracking & Counting

Owns \`centroid_tracker.py\`, \`line_counter.py\`, and \`visualization.py\`.

Deliverable: stable track IDs, directional one-time counting, annotated video, event log and metrics. Write tests for missed frames, jitter, duplicate counts and reverse motion.

## Shared

- \`models.py\` and \`pipeline.py\` contracts are jointly reviewed.
- Both members collect data, discuss ground truth, integrate the pipeline and document limitations.
- All feature changes go through pull requests after initialization.
