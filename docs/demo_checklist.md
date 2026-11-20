# Demo and rehearsal checklist

## Before a demo

- Install the package and run `python -m pytest -q`.
- Run `python scripts/run_synthetic_demo.py --out results/synthetic-demo`; confirm the annotated file opens and the event CSV contains the two expected synthetic crossings.
- For the supplied clips, use config/clip1.yaml or config/clip2.yaml. Both videos are 1920x1080 and were checked with clip-specific ROI and vertical line x=960, direction right, hysteresis 10 px. Current accuracy, FPS, event times and hashes are in the 2026-11-20 report. Use a new CSV path per run.
- Keep output files in a writable directory and use `--no-display` when no GUI is available.

## Optional camera check

The current runtime did not include a verified Logitech Brio 105. On the demo machine, connect the Brio, close other camera applications, and run:

```powershell
python scripts/probe_camera.py --source 0 --seconds 3 --out results/camera_probe.json
python -m conveyor_counter.main --source 0 --config config/default.yaml --events results/camera_events.csv --save results/camera_annotated.mp4
```

Confirm the live image, resolution, ROI, vertical line, IDs and count. Start with an empty belt, place one carton left of the configured line, and let it cross right once. Move it back across in reverse and check that the directional counter does not increment. Wiggle it near the 10 px hysteresis band and check that the total remains stable. Stop the process and start it again with a separate CSV path; confirm the new session starts at total 0 and records its own events. A carton repositioned and sent right again within one session may receive a new track ID and be counted again. Record camera index, resolution, source FPS, lighting, config and output paths. Report a hardware pass only after this scenario succeeds on the Brio 105.

## Rehearsal order

1. State the goal and scope: classical detection, centroid tracking and directional counting.
2. Show the pipeline diagram and explain the full-frame versus ROI coordinate contract.
3. Run the synthetic demo and inspect its event CSV and annotated video.
4. Run the supplied clips with their clip-specific configs and compare event CSVs with labels at 0.5-second tolerance.
5. Show the 6/6 results and headless rates separately from the slower MP4 render rates. Mark the Brio 105 rehearsal and editable slide deck as pending until verified.

The synthetic demo is suitable for checking the software flow. It does not replace a real-footage rehearsal or establish accuracy on actual cartons.
