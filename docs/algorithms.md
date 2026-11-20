# Algorithms and run protocol

## Detection

Each frame is cropped to its configured ROI without resizing. The detector converts the crop to grayscale, optionally blurs it, estimates foreground with the configured median-background or MOG2 model, suppresses configured dark pixels, applies morphology, and extracts connected components within the area limits. It returns `(detections, mask)`: detections have full-frame coordinates; the mask remains ROI-sized. See the [detection guide](detection_guide.md) for detector parameters and component behavior.

## Tracking

For every update, the tracker computes Euclidean distances between centroids of existing tracks and new detections. It sorts all candidate pairs by `(distance, track_id, detection_index)` and greedily accepts the nearest unclaimed pair while distance is at most `max_match_distance`. This is one-to-one matching with deterministic tie handling; it does not predict motion.

An unmatched track increments `missing_frames` and stays active through `max_missing_frames`; it is then removed. A reacquired detection can retain an ID only if it is still active and lies within the distance gate of the last stored centroid. IDs increase monotonically for one run. A new process resets IDs and tracker state.

## Directional line counting

The configured direction chooses axis `x` for `left/right` or `y` for `up/down`. Let line coordinate be `L` and hysteresis be `h`:

- Increasing directions (`right`, `down`) establish the starting side below `L-h` and cross at a later observation above `L+h`.
- Decreasing directions (`left`, `up`) establish the starting side above `L+h` and cross at a later observation below `L-h`.
- Positions inside the band, exactly on either boundary, or in a track with `missing_frames > 0` do not establish or trigger a crossing.
- A track first seen after the line has no remembered starting side and is not counted. Each track ID is counted at most once per process run.

The counter filters direction while the tracker may preserve an ID across reversal. Because matching uses centroids and no appearance model, an object lost beyond the missing-frame limit may receive a new ID and could be counted again; the two-carton clips cannot establish general occlusion robustness.

## Event timing and evaluation

On crossing, the pipeline records the current zero-based source frame and `time_s = frame / source_fps`. Invalid source FPS falls back to 30. Processing wall time is used only for the reported mean processing FPS, not event timestamps. CSV output uses `frame,time_s,track_id` and is replaced for each run.

`scripts/evaluate_counts.py` compares predicted and labelled crossing times using one-to-one matches within the inclusive configured tolerance (default 0.5 seconds). It reports TP, FP, FN, precision, recall, F1, predicted/true totals, and signed count error. Event labels support counting evaluation only; frame-level detection metrics require bounding-box annotations.

## Validation and limits

Unit and synthetic-video tests cover empty/new/persistent/lost tracks, one-to-one assignment, tie ordering, distance gating, reacquisition/expiry, direction, reverse movement, hysteresis, deduplication, sessions, CSV schema, overlay, and end-to-end file handling. At code SHA 0ff67b3, three real headless runs per clip each measured 6 TP/0 FP/0 FN; median rates were 42.43 FPS and 35.51 FPS against sources near 29.93/29.94 FPS. Event IDs identify track instances. A track that expires or fails the distance gate may be recreated with a higher ID, and the same physical carton can generate another event if that new track crosses in the counted direction during the same session. See the current run report and historical baseline. The approved per-clip target remains 6 TP, 0 FP, 0 FN. Brio 105 hardware verification remains pending.

## References

- Gonzalez & Woods, *Digital Image Processing*, 2nd ed.: background subtraction, thresholding, morphology, and motion segmentation.
- Szeliski, *Computer Vision: Algorithms and Applications*, 2nd ed.: §3.3.3 binary image processing, §7.1.5 feature tracking, §7.2.2 contour detection, §9.4.4 video object tracking.

Centroid matching and the line-crossing state rules are implementation choices for this project; they are not claimed as algorithms directly specified by those references.
