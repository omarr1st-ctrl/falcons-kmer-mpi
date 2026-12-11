#!/bin/bash
set -eu
cd "$(dirname "$0")"
docker compose up -d --wait >/dev/null
# The course containers share this work volume.
folder=$(docker exec -u student falcons-kmer-node0 mktemp -d /home/student/work/falcons-kmer.XXXXXX)
for file in count_kmers.py k12.fna.gz; do
    docker exec -i -u student falcons-kmer-node0 tee "$folder/$file" < "$file" >/dev/null
done
for attempt in {1..30}; do
    if docker exec -u student falcons-kmer-node0 ssh -o BatchMode=yes -o ConnectTimeout=2 node1 true 2>/dev/null &&
       docker exec -u student falcons-kmer-node0 ssh -o BatchMode=yes -o ConnectTimeout=2 node2 true 2>/dev/null; then break; fi
    sleep 1
done
docker exec -u student falcons-kmer-node0 python3 "$folder/count_kmers.py" "$folder/k12.fna.gz"
docker exec -u student falcons-kmer-node0 mpirun --host node0,node1,node2 --map-by node -np 3 python3 "$folder/count_kmers.py" "$folder/k12.fna.gz" --mpi
