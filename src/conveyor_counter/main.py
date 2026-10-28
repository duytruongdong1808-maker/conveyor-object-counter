"""Command-line entry point for the project skeleton."""

import argparse


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="conveyor-counter",
        description="Conveyor Object Counter — project skeleton (algorithms not implemented).",
    )
    parser.add_argument("--source", default="0", help="Webcam index or video file path")
    parser.add_argument("--config", default="config/default.yaml", help="YAML config path")
    parser.add_argument("--no-display", action="store_true", help="Reserved for future headless mode")
    return parser


def main() -> int:
    parser = build_parser()
    parser.parse_args()
    print("Project skeleton initialized. Video processing is not implemented yet.")
    print("See docs/development_plan.md for Week 1 tasks.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
