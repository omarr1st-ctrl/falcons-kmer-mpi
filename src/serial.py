"""Serial reference k-mer counter: one Python process, overlapping windows.

Author: Ibrahim Osman (serial baseline, src/serial.py).

Timing definition agreed with the MPI owner (Marwan):
the recorded counting time is one call to ``count(seq, k)`` measured with
``time.perf_counter()``. Reading and validating the FASTA file happens before
the timer starts and is not part of the counting time.
"""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
import time

try:  # package import: python3 -m src.serial
    from .fasta import read_record
except ImportError:  # direct script import from the project root
    from src.fasta import read_record

__all__ = ["count"]


def count(seq: str, k: int) -> Counter:
    """Count every overlapping word of length ``k`` in ``seq``.

    One count per valid start position, stepping one base at a time, from the
    first base to the last. The sequence is never wrapped, so there are
    ``max(0, len(seq) - k + 1)`` windows in total.

    ``k > len(seq)`` returns an empty counter. ``k < 1`` raises ``ValueError``.
    """
    if not isinstance(k, int) or isinstance(k, bool):
        raise TypeError(f"k must be an int, got {type(k).__name__}")
    if k < 1:
        raise ValueError(f"k must be 1 or more, got {k}")
    windows = len(seq) - k + 1
    if windows <= 0:
        return Counter()
    return Counter(seq[start:start + k] for start in range(windows))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Count forward-strand k-mers serially.")
    parser.add_argument("fasta", type=Path, help="one unambiguous, linearized FASTA record (.fna, .fasta or .gz)")
    parser.add_argument("--k", type=int, default=5, help="word length (default: 5)")
    args = parser.parse_args(argv)
    if args.k < 1:
        print(f"Invalid k: k must be 1 or more, got {args.k}")
        return 2

    try:
        seq = read_record(args.fasta)
    except (ValueError, OSError) as error:
        print(f"Input error: {error}")
        return 1

    start = time.perf_counter()
    result = count(seq, args.k)
    elapsed = time.perf_counter() - start

    print(
        f"Serial: {len(seq):,} bases | k={args.k} | {sum(result.values()):,} windows | "
        f"{len(result):,} distinct | counting {elapsed:.3f}s"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
