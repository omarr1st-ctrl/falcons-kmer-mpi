# Shared setup for the demo and benchmark launchers. Run from the repository root.
on_root() { docker compose exec -T -u student node0 "$@"; }

stage_project() {
    docker compose up -d --wait
    job_dir=$(on_root mktemp -d /home/student/work/falcons-run.XXXXXX)
    trap 'on_root rm -rf -- "$job_dir"' EXIT
    COPYFILE_DISABLE=1 tar --format=ustar -cf - src/*.py tests/*.py benchmarks/*.py data/example.fasta count_kmers.py k12.fna.gz |
        on_root tar -xf - -C "$job_dir"
    for attempt in {1..30}; do
        if on_root ssh -o BatchMode=yes -o ConnectTimeout=2 node1 true 2>/dev/null &&
           on_root ssh -o BatchMode=yes -o ConnectTimeout=2 node2 true 2>/dev/null; then
            return 0
        fi
        sleep 1
    done
    echo 'node0 could not reach both MPI peers over SSH.' >&2
    return 1
}

root_python() { docker compose exec -T -u student -w "$job_dir" node0 python3 "$@"; }
mpi_python() {
    local ranks=$1
    shift
    on_root mpirun --host node0,node1,node2 --map-by node --oversubscribe \
        --wdir "$job_dir" -np "$ranks" python3 "$@"
}
