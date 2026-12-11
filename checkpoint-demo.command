#!/bin/bash
set -eu
cd "$(dirname "$0")"
echo '1. Start the three course containers'
docker compose up -d --wait
for attempt in {1..30}; do
    if docker exec -u student falcons-kmer-node0 ssh -o BatchMode=yes -o ConnectTimeout=2 node1 true 2>/dev/null &&
       docker exec -u student falcons-kmer-node0 ssh -o BatchMode=yes -o ConnectTimeout=2 node2 true 2>/dev/null; then break; fi
    sleep 1
done
echo 'MPI launch: one process per container'
docker exec -u student falcons-kmer-node0 mpirun --host node0,node1,node2 --map-by node -np 3 hostname
folder=$(docker exec -u student falcons-kmer-node0 mktemp -d /home/student/work/falcons-review.XXXXXX)
docker exec -u student falcons-kmer-node0 mkdir -p "$folder/src" "$folder/data"
for file in src/__init__.py src/fasta.py src/serial.py data/example.fasta count_kmers.py k12.fna.gz; do
    docker exec -i -u student falcons-kmer-node0 tee "$folder/$file" < "$file" >/dev/null
done
echo '2. Small example: check each word by hand'
docker exec -u student -w "$folder" falcons-kmer-node0 python3 -c "from pathlib import Path; from src.fasta import read_record; from src.serial import count; s=read_record(Path('data/example.fasta')); counts=count(s,3); print(s, dict(counts)); assert counts == {'ACG':1,'CGT':1,'GTA':1,'TAC':1}"
echo '3. Team serial baseline on node0'
docker exec -u student -w "$folder" falcons-kmer-node0 python3 -m src.serial k12.fna.gz --k 5
echo '4. Run the existing MPI checkpoint and its full frequency check'
docker exec -u student falcons-kmer-node0 mpirun --host node0,node1,node2 --map-by node -np 3 python3 "$folder/count_kmers.py" "$folder/k12.fna.gz" --mpi
echo 'Selected experiment: hold the input fixed; vary k (3, 5, 7) and rank count. Measure merge time, distinct words, and total time.'
