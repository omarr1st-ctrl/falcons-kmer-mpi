"""Count forward-strand k-mers in one unambiguous, linearized FASTA record."""
import argparse
from collections import Counter
import gzip
from pathlib import Path
import time


def read_record(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt") as stream:
        if not stream.readline().startswith(">"):
            raise ValueError("Expected a FASTA header")
        rows = [line.strip().upper() for line in stream]
    if any(row.startswith(">") for row in rows):
        raise ValueError("Use a single FASTA record")
    seq = "".join(rows)
    if set(seq) - set("ACGT"):
        raise ValueError("This demo expects unambiguous A/C/G/T bases")
    return seq


def count(seq, k):
    return Counter(seq[i:i+k] for i in range(len(seq) - k + 1))


def chunks(seq, k, ranks):
    # Partition start positions. Each chunk also contains the last window's tail.
    starts = max(0, len(seq) - k + 1)
    for rank in range(ranks):
        left = rank * starts // ranks
        right = (rank + 1) * starts // ranks
        yield seq[left:right+k-1] if right > left else ""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fasta", type=Path)
    parser.add_argument("--k", type=int, default=5)
    parser.add_argument("--mpi", action="store_true")
    args = parser.parse_args()
    if args.k < 1:
        parser.error("k must be positive")
    if not args.mpi:
        seq = read_record(args.fasta)
        start = time.perf_counter()
        result = count(seq, args.k)
        print(f"Serial: {len(seq):,} bases | k={args.k} | {sum(result.values()):,} windows | {len(result):,} distinct | counting {time.perf_counter()-start:.3f}s")
        return

    from mpi4py import MPI
    comm = MPI.COMM_WORLD
    if comm.rank == 0:
        try:
            seq = read_record(args.fasta)
        except (ValueError, OSError) as error:
            print(f"Input error: {error}", flush=True)
            comm.Abort(1)
        pieces = list(chunks(seq, args.k, comm.size))
    else:
        pieces = None
    local = count(comm.scatter(pieces, root=0), args.k)
    partials = comm.gather(local, root=0)
    hosts = comm.gather(MPI.Get_processor_name(), root=0)
    if comm.rank == 0:
        combined = Counter()
        for partial in partials:
            combined.update(partial)
        if combined != count(seq, args.k):
            raise RuntimeError("Parallel and serial count dictionaries differ")
        print(f"MPI: {', '.join(hosts)} | {sum(combined.values()):,} windows | all {len(combined):,} counts match the serial baseline")


if __name__ == "__main__":
    main()
