# Falcons K-mer Counter

SCx61 distributed computing project. Count every overlapping word of length k in a DNA sequence, first in one Python process and then across MPI ranks. The ranks own different starting positions and read up to k−1 extra bases so that each window is counted exactly once.

## Run the Wednesday checkpoint

The serial baseline needs Python 3 and its standard library.

```sh
python3 count_kmers.py k12.fna.gz --k 5
```

For the course demo, start Docker Desktop on a machine with the Week 2 course containers (node0, node1 and node2), their shared work volume, Open MPI and mpi4py. From the project directory, run:

```sh
bash demo.command
```

The launcher starts the containers, runs the serial baseline and checks the three-rank count against it. The [recorded run](run.txt) found 4,641,648 windows and 1,024 distinct 5-mers. Every frequency matched.

## Materials

- [Discussion guide](discussion.md)
- [Team roles and individual work files](TEAM_ROLES.md)
- [K-12 reference sequence, NCBI RefSeq NC_000913.3](https://www.ncbi.nlm.nih.gov/nuccore/NC_000913.3)

The planned extension compares k = 3, 5 and 7 to measure how the size of the frequency tables affects merge time as the rank count changes.
