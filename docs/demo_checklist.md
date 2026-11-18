# Demo and rehearsal checklist

## Before a demo

- Install the package and run `python -m pytest -q`.
- Run `python scripts/run_synthetic_demo.py --out results/synthetic-demo`; confirm the annotated file opens and the event CSV contains the two expected synthetic crossings.
- For a real clip, select its config, verify frame dimensions and source FPS, and check that ROI and line coordinates fit the native frame. The current clip configs assume `line_position: 960`, `direction: right` and have not been visually confirmed against the missing footage.
- Keep output files in a writable directory and use `--no-display` when no GUI is available.

## Optional camera check

The current runtime did not include a verified Logitech Brio 105. On the demo machine, connect the Brio, close other camera applications, and run:

```powershell
python scripts/probe_camera.py --source 0 --seconds 3 --out results/camera_probe.json
python -m conveyor_counter.main --source 0 --config config/default.yaml --events results/camera_events.csv --save results/camera_annotated.mp4
```

Confirm the live image, ROI, vertical line, IDs and count are visible. Move one carton across the line in the configured direction, then in reverse. Stop with `q`; restart the command and confirm the event CSV begins a new session. Record the camera mode, resolution, source FPS, lighting, config and output paths. Do not report a hardware pass until this check is completed on the Brio 105.

## Rehearsal order

1. State the goal and scope: classical detection, centroid tracking and directional counting.
2. Show the pipeline diagram and explain the full-frame versus ROI coordinate contract.
3. Run the synthetic demo and inspect its event CSV and annotated video.
4. If the original clips are supplied, run both clip configs and compare event CSVs with the labels at 0.5-second tolerance.
5. Show measured results and limitations separately; label synthetic evidence and any unverified real-video or hardware work clearly.

The synthetic demo is suitable for checking the software flow. It does not replace a real-footage rehearsal or establish accuracy on actual cartons.
