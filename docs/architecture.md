# Architecture

## Processing path

```text
Camera or video source
        |
        v
OpenCV capture -> preprocess -> foreground model -> clean mask -> connected components
                                                         |
                                                         v
                                             Detection objects (full-frame coordinates)
                                                         |
                                                         v
                                     greedy centroid tracker -> active Track objects
                                                         |
                                                         v
                                      directional line counter + hysteresis state
                                               |                    |
                                               v                    v
                                      event CSV rows         cumulative count
                                               \                    /
                                                overlay / optional video
```

`run_pipeline` owns one fresh detector, tracker, and counter per invocation. It opens the configured source, processes frames in source order, releases the capture/writer/CSV on EOF or error, and optionally opens a preview window or writes annotated video. Headless mode does not require a camera or GUI.

## Shared contracts

- `Detection(bbox, centroid, area)` describes one frame. `bbox=(x,y,w,h)` and `centroid=(cx,cy)` use full-frame coordinates. A detector mask is ROI-sized.
- `Track(track_id, centroid, bbox, missing_frames)` has a session-stable integer ID. Missing tracks remain visible for the configured number of frames but cannot create count events.
- Coordinates start at the upper-left; x increases rightward and y increases downward. The detector does not resize the input. ROI, virtual line, boxes, and event overlay stay in native-frame coordinates.
- `direction` selects both axis and positive side: `left/right` use x; `up/down` use y. `line_position` is a coordinate on that axis.
- Event CSV schema is `frame,time_s,track_id`. Frame indices are zero-based. `time_s=frame/source_fps`, using 30 FPS if the capture source reports an invalid rate.

## Configuration

config/default.yaml contains general starting values. config/clip1.yaml and config/clip2.yaml carry clip-specific native-frame ROIs and detector warm-up/area thresholds. Both use line_position: 960, direction: right, and hysteresis_px: 10, following the handoff description. The two supplied 1920x1080 clips were inspected with the line and ROI overlays at native size.

The CLI accepts the source, config, foreground method, output paths, headless mode, and an optional frame limit. `--source` overrides `video.source`. Per-run CSV output is opened in write mode, so a new invocation starts a new counting/logging session.

## Current validation boundary

Synthetic tests cover the pipeline and output files. At code SHA 0ff67b3, three complete headless runs per supplied clip returned 6 TP/0 FP/0 FN at 0.5-second tolerance. Median throughput was 42.43 FPS for clip1 and 35.51 FPS for clip2, above source FPS. Clip1's early misses at 0.601 s and 4.444 s were traced to its prior 150-frame warm-up; the current one-frame seed detects both causally. The Brio 105 hardware check remains unverified. See project knowledge, the current and historical real-footage reports, and the demo checklist.
