#!/bin/bash
# Record serial and MPI timings on the three course containers.
#
#   bash benchmarks/run_benchmarks.command          # k=5, ranks 1 2 3, 3 trials
#   K="3 5 7" RANKS="1 2 3 4" TRIALS=5 bash benchmarks/run_benchmarks.command
#
# Needs Docker Desktop with the Week 2 course containers (node0, node1, node2),
# their shared work volume, Open MPI and mpi4py. The timer starts after the file
# is read, so reading the FASTA and starting mpirun are not measured.
set -eu
cd "$(dirname "$0")/.."
K=${K:-5}
TRIALS=${TRIALS:-3}
RANKS=${RANKS:-"1 2 3"}

docker start node0 node1 node2 >/dev/null
folder=$(docker exec -u student node0 mktemp -d /home/student/work/falcons-bench.XXXXXX)
docker exec -u student node0 mkdir -p "$folder/benchmarks"
for file in count_kmers.py k12.fna.gz; do
    docker exec -i -u student node0 tee "$folder/$file" < "$file" >/dev/null
done
for file in benchmarks/benchmark.py benchmarks/plot_timings.py; do
    docker exec -i -u student node0 tee "$folder/$file" < "$file" >/dev/null
done

for attempt in {1..30}; do
    if docker exec -u student node0 ssh -o BatchMode=yes -o ConnectTimeout=2 node1 true 2>/dev/null &&
       docker exec -u student node0 ssh -o BatchMode=yes -o ConnectTimeout=2 node2 true 2>/dev/null; then break; fi
    sleep 1
done

mkdir -p results
for k in $K; do
    docker exec -u student node0 python3 "$folder/benchmarks/benchmark.py" \
        "$folder/k12.fna.gz" --k "$k" --trials "$TRIALS"
    for np in $RANKS; do
        docker exec -u student node0 mpirun --host node0,node1,node2 --map-by node \
            --oversubscribe -np "$np" python3 "$folder/benchmarks/benchmark.py" \
            "$folder/k12.fna.gz" --k "$k" --mpi --ranks "$np" --trials "$TRIALS"
    done
done

docker exec -u student node0 python3 "$folder/benchmarks/benchmark.py" --summarize
for file in timings.csv merge_times.csv summary.csv; do
    if docker exec -u student node0 test -f "$folder/results/$file"; then
        docker exec -u student node0 cat "$folder/results/$file" > "results/$file"
    fi
done
echo "results written to results/timings.csv, results/merge_times.csv and results/summary.csv"
