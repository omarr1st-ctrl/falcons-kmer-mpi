# Benchmark harness

Measures one question: for the same input and the same `k`, is the time saved by
counting across ranks larger than the cost of splitting the text and merging the
counters?

`benchmark.py` records every trial, `plot_timings.py` draws the chart, and
`run_benchmarks.command` runs both versions on the course containers.

## What the timer covers

Agreed with the MPI owner before the first measurement:

- **serial** — one call to `count(seq, k)`. Reading the FASTA file and starting
  the interpreter are outside the timer.
- **MPI** — a `Barrier` before the start, then from the beginning of splitting the
  text and scattering the chunks to the end of merging the last rank's counter.
  Reading the file and `mpirun` start-up are outside the timer. Every rank reports
  its own elapsed time and the largest one is recorded, so a slow rank is not
  hidden by an average.
- The counts are compared with the serial baseline **after** the timer stops, so
  verification never inflates the measurement.
- Each configuration gets one warm-up run and then at least three recorded trials.

The three lab containers share one physical machine, so the recorded speedup
shows what the course setup can do, not what three separate hosts would do. The
`hosts` column records the real container names for that reason.

## Running it

```sh
bash benchmarks/run_benchmarks.command            # k=3,5,7; ranks 1,2,3; 3 trials
K="3 5 7" RANKS="1 2 3 4" TRIALS=5 bash benchmarks/run_benchmarks.command
```

Or by hand, inside the container that has the shared work volume:

```sh
python3 benchmarks/benchmark.py k12.fna.gz --k 5 --trials 3
mpirun --host node0,node1,node2 --map-by node -np 3 \
    python3 benchmarks/benchmark.py k12.fna.gz --k 5 --mpi --ranks 3 --trials 3
python3 benchmarks/benchmark.py --summarize
python3 benchmarks/plot_timings.py
```

`--summarize` prints the medians, the speedup against serial for the same input
and `k`, the median merge time and the number of distinct words, and writes
`results/summary.csv`.

## Files

| File | Contents |
| --- | --- |
| `results/timings.csv` | raw trials: `input,bases,k,mode,ranks,hosts,trial,seconds` |
| `results/merge_times.csv` | MPI only: `input,bases,k,ranks,hosts,trial,merge_seconds,distinct` |
| `results/summary.csv` | medians, speedup, merge median and distinct counts |
| `results/timings.png` | median runtime and speedup against the rank count |

The committed CSVs contain the final cluster run. Each launcher run stages a fresh
work directory, writes new measurements, and replaces the local CSVs after summarizing.
Regenerate the chart with `python3 benchmarks/plot_timings.py` (requires Matplotlib).

## Experiment plan

Defined before any number is recorded, so the table answers one question at a time.

| Step | Input | k | Modes | Trials | Why |
| --- | --- | --- | --- | --- | --- |
| 1 | `k12.fna.gz` | 5 | serial, MPI 1, 2, 3 ranks (4 if slots allow) | 1 warm-up + 3 | the one complete comparison: is the saving bigger than the cost of splitting and merging? |
| 2 | `k12.fna.gz` | 3 and 7 | serial, MPI at the same ranks | 1 warm-up + 3 | after the extension is approved: does the size of the frequency table change the merge cost? |

`k12.fna.gz` stays the input for every row, so the comparison never mixes two files.
`hosts` records the container names that actually ran; the three lab containers share
one machine, so a speedup below the ideal line is expected and worth explaining.
