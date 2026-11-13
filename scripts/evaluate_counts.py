"""Evaluate crossing events against manually labelled crossing times."""

from __future__ import annotations

import argparse

from conveyor_counter.evaluation import match_events, read_events, read_ground_truth


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--events", required=True)
    parser.add_argument("--truth", required=True)
    parser.add_argument("--tolerance", type=float, default=0.5)
    args = parser.parse_args(argv)
    metrics = match_events(read_events(args.events), read_ground_truth(args.truth), args.tolerance)
    print(f"{'Metric':<18} Value")
    for name in ("tp", "fp", "fn", "precision", "recall", "f1", "true_count",
                 "predicted_count", "count_error"):
        value = getattr(metrics, name)
        print(f"{name:<18} {value:.4f}" if isinstance(value, float) else f"{name:<18} {value}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
