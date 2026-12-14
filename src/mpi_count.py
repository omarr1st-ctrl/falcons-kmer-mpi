"""Distributed k-mer counting with MPI.

Run from the project root:
    mpirun --host node0,node1,node2 --map-by node -np 3 \\
        python3 -m src.mpi_count k12.fna.gz --k 5
"""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
import time

from mpi4py import MPI

from count_kmers import chunks
from .fasta import read_record
from .serial import count


def distributed_count(seq_on_root: str | None, k: int, comm, *, merge_times=None) -> Counter | None:
    """Distribute start positions, count local windows, and merge on rank 0.

    Rank 0 supplies the complete sequence and receives the final Counter.
    Every other rank supplies None and returns None.
    """
    rank = comm.Get_rank()
    size = comm.Get_size()

    if k < 1:
        raise ValueError("k must be positive")

    if rank == 0:
        if seq_on_root is None:
            raise ValueError("rank 0 must provide the DNA sequence")
        pieces = list(chunks(seq_on_root, k, size))
    else:
        pieces = None

    local_seq = comm.scatter(pieces, root=0)
    local_counts = count(local_seq, k)
    partial_counts = comm.gather(local_counts, root=0)

    if rank == 0:
        if merge_times is not None:
            merge_start = time.perf_counter()
        combined = Counter()
        for partial in partial_counts:
            combined.update(partial)
        if merge_times is not None:
            merge_times.append(time.perf_counter() - merge_start)
        return combined

    return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fasta", type=Path)
    parser.add_argument("--k", type=int, default=5)
    args = parser.parse_args(argv)

    if args.k < 1:
        parser.error("k must be positive")

    comm = MPI.COMM_WORLD
    rank = comm.Get_rank()

    if rank == 0:
        try:
            seq = read_record(args.fasta)
        except (ValueError, OSError) as error:
            print(f"Input error: {error}", flush=True)
            comm.Abort(1)
    else:
        seq = None

    # Gather processor names before timing so reporting is not included.
    host = MPI.Get_processor_name()
    hosts = comm.gather(host, root=0)

    comm.Barrier()
    start_time = time.perf_counter()
    result = distributed_count(seq, args.k, comm)
    elapsed = time.perf_counter() - start_time

    if rank == 0:
        # The serial reference is deliberately calculated after the timer.
        reference = count(seq, args.k)
        if result != reference:
            raise RuntimeError(
                "Parallel and serial count dictionaries differ"
            )

        print(
            "MPI ranks on nodes: "
            + ", ".join(f"{r}={name}" for r, name in enumerate(hosts))
        )
        print(
            f"{len(seq):,} bases | k={args.k} | "
            f"{sum(result.values()):,} windows | "
            f"{len(result):,} distinct k-mers | "
            f"distributed count and merge: {elapsed:.6f}s"
        )
        print("All k-mer counts match the serial reference.")

        for kmer, frequency in sorted(result.items()):
            print(f"{kmer}\t{frequency}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
