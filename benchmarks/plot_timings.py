#!/usr/bin/env python3
"""Draw the timing and speedup chart from results/timings.csv.

    python3 benchmarks/plot_timings.py            # writes results/timings.png
    python3 benchmarks/plot_timings.py --csv results/timings.csv --out results/timings.png

The left panel is the median runtime against the rank count for every measured k.
The right panel is the speedup, median serial time divided by median MPI time for
the same input and k, with the ideal line for reference. Needs matplotlib.
"""
from __future__ import annotations

import argparse
import csv
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_rows(path: Path) -> list[dict]:
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--csv", default=str(ROOT / "results" / "timings.csv"))
    parser.add_argument("--out", default=str(ROOT / "results" / "timings.png"))
    args = parser.parse_args()

    rows = load_rows(Path(args.csv))
    if not rows:
        raise SystemExit(f"{args.csv} has no measurements yet")

    medians: dict[tuple[str, int, str, int], float] = {}
    grouped: dict[tuple[str, int, str, int], list[float]] = {}
    for row in rows:
        key = (row["input"], int(row["k"]), row["mode"], int(row["ranks"]))
        grouped.setdefault(key, []).append(float(row["seconds"]))
    for key, values in grouped.items():
        medians[key] = statistics.median(values)

    labels = sorted({key[0] for key in medians})
    ks = sorted({key[1] for key in medians})
    serial = {(key[0], key[1]): value for key, value in medians.items() if key[2] == "serial"}
    mpi = {
        (key[0], key[1], key[3]): value for key, value in medians.items() if key[2] == "mpi"
    }
    rank_counts = sorted({key[2] for key in mpi})

    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    figure, (time_axis, speed_axis) = plt.subplots(1, 2, figsize=(11, 4.2))
    colors = plt.rcParams["axes.prop_cycle"].by_key()["color"]

    for index, k in enumerate(ks):
        color = colors[index % len(colors)]
        points = [(ranks, mpi[(label, k, ranks)]) for label in labels for ranks in rank_counts if (label, k, ranks) in mpi]
        if points:
            time_axis.plot([p[0] for p in points], [p[1] for p in points], "o-", color=color, label=f"k={k}")
            baseline = serial.get((labels[0], k))
            if baseline:
                time_axis.axhline(baseline, color=color, linestyle="--", linewidth=1, alpha=0.6)
                time_axis.annotate(
                    f"serial k={k}", xy=(rank_counts[0], baseline), xytext=(2, 4),
                    textcoords="offset points", color=color, fontsize=8,
                )

    time_axis.set_xlabel("MPI ranks")
    time_axis.set_ylabel("median runtime (s)")
    time_axis.set_title("Median runtime, timer includes split, scatter and merge")
    time_axis.set_xticks(rank_counts)
    time_axis.grid(alpha=0.3)
    time_axis.legend(fontsize=8)

    for index, k in enumerate(ks):
        color = colors[index % len(colors)]
        points = []
        for ranks in rank_counts:
            baseline = serial.get((labels[0], k))
            value = mpi.get((labels[0], k, ranks))
            if baseline and value:
                points.append((ranks, baseline / value))
        if points:
            speed_axis.plot([p[0] for p in points], [p[1] for p in points], "o-", color=color, label=f"k={k}")

    speed_axis.plot(rank_counts, rank_counts, "k:", linewidth=1, label="ideal")
    speed_axis.axhline(1.0, color="grey", linewidth=0.8)
    speed_axis.set_xlabel("MPI ranks")
    speed_axis.set_ylabel("speedup vs serial")
    speed_axis.set_title("Speedup, serial median divided by MPI median")
    speed_axis.set_xticks(rank_counts)
    speed_axis.grid(alpha=0.3)
    speed_axis.legend(fontsize=8)

    figure.tight_layout()
    output = Path(args.out)
    output.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(output, dpi=160)
    print(f"wrote {output}")


if __name__ == "__main__":
    main()
