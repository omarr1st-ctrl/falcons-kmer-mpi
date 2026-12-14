# Sequence Source & Input Documentation

## Reference Genome (`k12.fna.gz`)

- **File:** `k12.fna.gz` (at the repository root)
- **Organism:** *Escherichia coli* str. K-12 substr. MG1655, complete genome
- **Source:** [NCBI Nucleotide, NC_000913.3](https://www.ncbi.nlm.nih.gov/nuccore/NC_000913.3)
- **Accession:** `NC_000913.3` (RefSeq assembly `GCF_000005845.2`)
- **FASTA Header:** `>NC_000913.3 Escherichia coli str. K-12 substr. MG1655, complete genome`
- **Expected Length:** `4,641,652` bases (unambiguous `A`, `C`, `G`, `T` only)
- **SHA-256 (`k12.fna.gz`):** `a96d3cfa58c88d477013c768f90a11d2386d42a70d566abfb6d9013dcbd24255`

Expected overlapping window counts (`N - k + 1`):
- `k = 3`: `4,641,650` windows (up to `4^3 = 64` distinct k-mers)
- `k = 5`: `4,641,648` windows (up to `4^5 = 1,024` distinct k-mers)
- `k = 7`: `4,641,646` windows (up to `4^7 = 16,384` distinct k-mers)

## How to Obtain the File

The file is already bundled at the repository root as `k12.fna.gz`. To re-download it from NCBI:

1. **Via Web Browser:**
   - Open [NCBI Nucleotide NC_000913.3](https://www.ncbi.nlm.nih.gov/nuccore/NC_000913.3).
   - Click **Send to** → **Complete Record** → **File** → Format: **FASTA** → **Create File**.
   - Rename the downloaded file to `k12.fna` and compress it:
     ```sh
     gzip -c k12.fna > k12.fna.gz
     ```
2. **Via Command Line (`curl`):**
   ```sh
   curl -fsSL "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=nuccore&id=NC_000913.3&rettype=fasta&retmode=text" \
     | gzip -c > k12.fna.gz
   ```

> **Note:** If the location of `k12.fna.gz` changes, notify Omar so `demo.command` and `checkpoint-demo.command` are updated accordingly.

## Team Small Example (`data/example.fasta`)

`data/example.fasta` is a 6-base multi-line, lowercase FASTA record used to verify line joining, case normalization, and hand-counted k-mer totals:

```text
>example
acgt
ac
```

`read_record(Path("data/example.fasta"))` returns `ACGTAC` exactly.

## Input Contract & Validation (`src/fasta.py`)

Both the serial baseline (`src/serial.py`) and the distributed counter share the same input contract:
- **Single record, forward strand only** (no reverse-complement merging, no circular wrap-around).
- **Plain or gzip-compressed FASTA** (`.fasta`, `.fna`, or `.gz`) via `read_record(path: Path) -> str`.
- **Rejection rules (all raise `ValueError` with an explicit reason):**
  1. Missing FASTA header (`>`) on the first line.
  2. More than one FASTA header (multi-record file).
  3. Any base outside unambiguous `A`, `C`, `G`, `T` (e.g., `N` or non-DNA characters).

## Quick Verification

From the repository root:

```sh
python3 -c "from pathlib import Path; from src.fasta import read_record; print(read_record(Path('data/example.fasta')))"
python3 -c "from pathlib import Path; from src.fasta import read_record; seq = read_record(Path('k12.fna.gz')); print(len(seq), sorted(set(seq)))"
python3 -m unittest discover -s tests -v
```
