#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source scripts/cluster.sh
stage_project
docker compose ps
root_python -m unittest discover -s tests -v
echo 'Four hand-counted windows on two ranks'
mpi_python 2 -m src.mpi_count data/example.fasta --k 3
echo 'One window on three ranks'
mpi_python 3 -m src.mpi_count data/example.fasta --k 6
echo 'Serial reference on the full input'
root_python -m src.serial k12.fna.gz --k 5
echo 'Full input on three ranks'
mpi_python 3 -m src.mpi_count k12.fna.gz --k 5 | awk 'NR <= 3'
