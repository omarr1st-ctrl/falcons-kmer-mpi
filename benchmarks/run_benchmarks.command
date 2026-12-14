#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
source scripts/cluster.sh
stage_project
for k in ${K:-3 5 7}; do
    root_python benchmarks/benchmark.py k12.fna.gz --k "$k" --trials "${TRIALS:-3}"
    for ranks in ${RANKS:-1 2 3}; do
        mpi_python "$ranks" benchmarks/benchmark.py k12.fna.gz --k "$k" --mpi \
            --ranks "$ranks" --trials "${TRIALS:-3}"
    done
done
root_python benchmarks/benchmark.py --summarize
mkdir -p results
for file in timings.csv merge_times.csv summary.csv; do
    on_root cat "$job_dir/results/$file" > "results/$file.tmp"
    mv "results/$file.tmp" "results/$file"
done
