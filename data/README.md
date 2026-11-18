# Data

- Put authorized source clips in `raw_videos/` and synthetic/test clips in `test_videos/`.
- Ground-truth crossing labels use `labels/clipN.csv` with columns `time_s,note`.
- Pipeline event output uses `frame,time_s,track_id`; compare it with labels using `scripts/evaluate_counts.py`.

Large videos and images are intentionally ignored by Git. Do not commit private or sensitive footage. Record the video checksum, config, source FPS, frame dimensions, and run commit for each real-footage benchmark.
