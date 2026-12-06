#!/usr/bin/env python3
"""Repeat serial and MPI k-mer timings and record them in results/timings.csv.

Timing boundaries, agreed with the MPI owner before measuring:

  serial  one call to count(seq, k). Reading the FASTA file is outside the timer.
  MPI     one Barrier, then from the start of splitting the text and scattering
          the chunks to the end of merging the last rank's counter. Reading the
          file and mpirun start-up are outside the timer. Every rank reports its
          own elapsed time and the largest one is the recorded value.

Every configuration gets one warm-up run, then at least three recorded trials.
The counts are compared with the serial baseline after the timer has stopped.

    # serial on the course cluster
    python3 benchmarks/benchmark.py k12.fna.gz --k 5 --trials 3

    # MPI with three ranks
    mpirun --host node0,node1,node2 --map-by node -np 3 \
        python3 benchmarks/benchmark.py k12.fna.gz --k 5 --mpi --ranks 3 --trials 3

    # medians, speedup and the summary table
    python3 benchmarks/benchmark.py --summarize
"""
from __future__ import annotations

import argparse
import csv
import socket
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from count_kmers import chunks, count, read_record  # noqa: E402

TIMINGS_HEADER = ["input", "bases", "k", "mode", "ranks", "hosts", "trial", "seconds"]
MERGE_HEADER = ["input", "bases", "k", "ranks", "hosts", "trial", "merge_seconds", "distinct"]
SUMMARY_HEADER = [
    "input", "k", "mode", "ranks", "trials", "median_seconds",
    "speedup_vs_serial", "median_merge_seconds", "distinct",
]


def append_rows(path: Path, header: list[str], rows: list[list]) -> None:
    """Append rows, writing the header first when the file is new or empty."""
    if not rows:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    new_file = not path.exists() or path.stat().st_size == 0
    with path.open("a", newline="") as handle:
        writer = csv.writer(handle)
        if new_file:
            writer.writerow(header)
        writer.writerows(rows)


def read_rows(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def median_or_none(values: list[float]) -> float | None:
    return statistics.median(values) if values else None


def run_serial(args) -> None:
    seq = read_record(args.fasta)
    label = args.label or args.fasta.name
    host = socket.gethostname()
    print(
        f"serial warm-up | {label} | {len(seq):,} bases | k={args.k} | "
        f"host {host} | file read and interpreter start excluded",
        flush=True,
    )
    count(seq, args.k)  # warm-up, not recorded

    rows = []
    for trial in range(1, args.trials + 1):
        started = time.perf_counter()
        result = count(seq, args.k)
        seconds = time.perf_counter() - started
        rows.append([label, len(seq), args.k, "serial", 1, host, trial, f"{seconds:.6f}"])
        print(
            f"  trial {trial}: {seconds:.4f}s | {sum(result.values()):,} windows | "
            f"{len(result):,} distinct",
            flush=True,
        )

    append_rows(Path(args.output), TIMINGS_HEADER, rows)
    recorded = [float(row[-1]) for row in rows]
    print(f"  median of {len(recorded)} trials: {statistics.median(recorded):.4f}s", flush=True)


def run_mpi(args) -> None:
    from mpi4py import MPI

    comm = MPI.COMM_WORLD
    rank, size = comm.rank, comm.size
    if args.ranks and size != args.ranks:
        if rank == 0:
            print(f"expected {args.ranks} ranks, mpirun started {size}", flush=True)
        comm.Abort(2)

    seq = read_record(args.fasta)  # read before the timer starts, on every rank
    label = args.label or args.fasta.name
    k = args.k

    def measure_once():
        """One full cycle; returns (elapsed_by_rank, merge_seconds, combined)."""
        comm.Barrier()
        started = MPI.Wtime()
        pieces = list(chunks(seq, k, size)) if rank == 0 else None
        data = comm.scatter(pieces, root=0)
        local = count(data, k)
        partials = comm.gather(local, root=0)
        merge_start = MPI.Wtime() if rank == 0 else None
        combined = None
        if rank == 0:
            combined = Counter()
            for partial in partials:
                combined.update(partial)
        finished = MPI.Wtime()
        elapsed = comm.gather(finished - started, root=0)
        hosts = comm.gather(MPI.Get_processor_name(), root=0)
        merge_seconds = (finished - merge_start) if rank == 0 else None
        return elapsed, merge_seconds, combined, hosts

    if rank == 0:
        print(
            f"MPI warm-up | {label} | {len(seq):,} bases | k={k} | {size} ranks | "
            "Barrier before start, timer stops after the last counter is merged; "
            "file read and mpirun start excluded",
            flush=True,
        )
    measure_once()  # warm-up, not recorded

    timing_rows, merge_rows = [], []
    for trial in range(1, args.trials + 1):
        elapsed, merge_seconds, combined, hosts = measure_once()
        if rank != 0:
            continue
        seconds = max(elapsed)
        # Verification happens after the timer has stopped.
        reference = count(seq, k)
        if combined != reference:
            print("  counts do not match the serial baseline", flush=True)
            comm.Abort(3)
        timing_rows.append([label, len(seq), k, "mpi", size, ",".join(hosts), trial, f"{seconds:.6f}"])
        merge_rows.append(
            [label, len(seq), k, size, ",".join(hosts), trial, f"{merge_seconds:.6f}", len(combined)]
        )
        print(
            f"  trial {trial}: {seconds:.4f}s (max of {size} ranks) | merge {merge_seconds:.4f}s | "
            f"hosts {', '.join(hosts)} | all {len(combined):,} counts match",
            flush=True,
        )

    if rank == 0:
        append_rows(Path(args.output), TIMINGS_HEADER, timing_rows)
        append_rows(Path(args.merge_output), MERGE_HEADER, merge_rows)
        recorded = [float(row[-1]) for row in timing_rows]
        print(f"  median of {len(recorded)} trials: {statistics.median(recorded):.4f}s", flush=True)


def summarize(args) -> None:
    timings = read_rows(Path(args.output))
    if not timings:
        print(f"no rows in {args.output} yet; run the serial and MPI measurements first")
        return
    merges = read_rows(Path(args.merge_output))

    groups: dict[tuple[str, int, str, int], list[float]] = {}
    hosts: dict[tuple[str, int, str, int], str] = {}
    for row in timings:
        key = (row["input"], int(row["k"]), row["mode"], int(row["ranks"]))
        groups.setdefault(key, []).append(float(row["seconds"]))
        hosts.setdefault(key, row["hosts"])

    serial_medians = {
        (key[0], key[1]): median_or_none(values)
        for key, values in groups.items()
        if key[2] == "serial"
    }
    merge_medians: dict[tuple[str, int, int], float] = {}
    distinct: dict[tuple[str, int, int], int] = {}
    for row in merges:
        key = (row["input"], int(row["k"]), int(row["ranks"]))
        merge_medians.setdefault(key, []).append(float(row["merge_seconds"]))  # type: ignore[arg-type]
        distinct[key] = int(row["distinct"])
    merge_medians = {key: statistics.median(values) for key, values in merge_medians.items()}  # type: ignore[assignment]

    print(f"{'input':<16}{'k':>3}{'mode':>8}{'ranks':>6}{'trials':>7}{'median s':>10}{'speedup':>9}{'merge s':>9}{'distinct':>9}  hosts")
    summary_rows = []
    for key in sorted(groups, key=lambda item: (item[0], item[1], item[2] != "serial", item[3])):
        label, k, mode, ranks = key
        values = groups[key]
        median = statistics.median(values)
        baseline = serial_medians.get((label, k))
        speedup = (baseline / median) if baseline and mode == "mpi" and median else None
        merge_median = merge_medians.get((label, k, ranks)) if mode == "mpi" else None
        distinct_count = distinct.get((label, k, ranks)) if mode == "mpi" else None
        print(
            f"{label:<16}{k:>3}{mode:>8}{ranks:>6}{len(values):>7}{median:>10.4f}"
            f"{(f'{speedup:.2f}x' if speedup else '-'):>9}"
            f"{(f'{merge_median:.4f}' if merge_median else '-'):>9}"
            f"{(str(distinct_count) if distinct_count else '-'):>9}  {hosts[key]}"
        )
        summary_rows.append([
            label, k, mode, ranks, len(values), f"{median:.6f}",
            f"{speedup:.4f}" if speedup else "",
            f"{merge_median:.6f}" if merge_median else "",
            distinct_count if distinct_count else "",
        ])

    summary_path = Path(args.summary_output)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    with summary_path.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(SUMMARY_HEADER)
        writer.writerows(summary_rows)
    print(f"\nsummary written to {summary_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("fasta", nargs="?", type=Path, help="FASTA file, for example k12.fna.gz")
    parser.add_argument("--k", type=int, default=5, help="word length (default 5)")
    parser.add_argument("--mpi", action="store_true", help="run the MPI version; start with mpirun")
    parser.add_argument("--ranks", type=int, help="expected number of MPI ranks, checked against mpirun")
    parser.add_argument("--trials", type=int, default=3, help="recorded trials after the warm-up (default 3)")
    parser.add_argument("--label", help="input name stored in the CSV (default: the file name)")
    parser.add_argument("--output", default=str(ROOT / "results" / "timings.csv"))
    parser.add_argument("--merge-output", default=str(ROOT / "results" / "merge_times.csv"))
    parser.add_argument("--summary-output", default=str(ROOT / "results" / "summary.csv"))
    parser.add_argument("--summarize", action="store_true", help="print medians and speedup from the CSV")
    args = parser.parse_args()

    if args.summarize:
        summarize(args)
        return
    if args.fasta is None:
        parser.error("a FASTA file is required unless --summarize is used")
    if args.k < 1:
        parser.error("k must be positive")
    if args.trials < 1:
        parser.error("at least one trial is required")

    if args.mpi:
        run_mpi(args)
    else:
        run_serial(args)


if __name__ == "__main__":
    main()
