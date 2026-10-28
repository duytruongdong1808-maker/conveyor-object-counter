# Algorithms — Planned Theory and Implementation Notes

This is a skeleton. Complete the implementation, mathematical derivation and citations as work progresses.

## Member 1: Detection

1. Preprocessing clips the configured ROI to the frame, records the clipped
   origin, converts BGR to grayscale and applies an optional Gaussian blur.
2. Background initialization uses the median of the first `init_frames`.
   Background differencing thresholds `abs(frame - background) > threshold`;
   a positive `learning_rate` updates background-only pixels with
   `accumulateWeighted`. The configured MOG2 method uses OpenCV's adaptive
   Gaussian mixture model and excludes shadow-labelled pixels. Both methods
   suppress detections during initialization.
3. Binary morphology applies opening followed by closing with a rectangular
   structuring element. A kernel size of 0 or 1 disables morphology.
4. Eight-connected components are filtered by inclusive minimum and maximum
   area. Bounding boxes and centroids receive the clipped ROI offset and are
   returned as `Detection` values in top-to-bottom, then left-to-right order.

`ParcelDetector.process(frame)` returns the detections and cleaned foreground
mask. `reset()` restarts background initialization for live preview use.

## Member 2: Tracking and Counting

1. Object association using Euclidean centroid distance.
2. Track lifecycle, missing frame tolerance and ID stability.
3. Directional crossing of \`line_y\` and duplicate prevention.
4. Event-level precision/recall and FPS.

## Reading references

- Gonzalez & Woods, *Digital Image Processing*, 2nd ed.: image subtraction, morphology, thresholding and motion segmentation.
- Szeliski, *Computer Vision: Algorithms and Applications*, 2nd ed.: §3.3.3, §7.1.5, §7.2.2, §9.4.4.

The line-crossing rules and centroid matching choices are engineering design decisions, not direct textbook algorithms. Add confirmed page/equation citations when writing the final report.
