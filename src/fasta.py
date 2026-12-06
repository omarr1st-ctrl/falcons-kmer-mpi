"""Read and validate one unambiguous, linearized FASTA record."""
import gzip
from pathlib import Path


def read_record(path: Path) -> str:
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt") as stream:
        if not stream.readline().startswith(">"):
            raise ValueError("Expected a FASTA header on the first line")
        rows = [line.strip().upper() for line in stream]
    if any(row.startswith(">") for row in rows):
        raise ValueError("Use a single FASTA record")
    seq = "".join(rows)
    invalid = sorted(set(seq) - set("ACGT"))
    if invalid:
        raise ValueError(f"Unexpected bases {invalid}; this demo expects unambiguous A/C/G/T bases")
    return seq
