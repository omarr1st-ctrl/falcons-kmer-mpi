"""Read and validate one unambiguous, linearized FASTA record.

Author: Ahmed Ayman (data preparation, src/fasta.py).
"""
import gzip
from pathlib import Path


def read_record(path: Path) -> str:
    """Read a plain or gzip-compressed single-record FASTA file.

    Strips the leading ``>`` header line, concatenates sequence lines, and
    uppercases the bases. Assumes one record on the forward strand with
    unambiguous ``A``, ``C``, ``G``, ``T`` bases only.

    Raises:
        ValueError: If the first line is not a ``>`` FASTA header, if a second
            record header is present, or if any base is outside ``A/C/G/T``.
    """
    path = Path(path)
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as stream:
        if not stream.readline().startswith(">"):
            raise ValueError("Expected a FASTA header on the first line")
        rows = [line.strip().upper() for line in stream]
    if any(row.startswith(">") for row in rows):
        raise ValueError("Use a single FASTA record")
    seq = "".join(rows)
    invalid = sorted(set(seq) - set("ACGT"))
    if invalid:
        raise ValueError(
            f"Unexpected bases {invalid}; this demo expects unambiguous A/C/G/T bases"
        )
    return seq
