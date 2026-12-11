# Falcons K-mer Counter

SCx61 distributed computing project. Count every overlapping word of length k in a DNA sequence, first in one Python process and then across MPI ranks. The ranks own different starting positions and read up to k−1 extra bases so that each window is counted exactly once.

## Run the Wednesday checkpoint

The serial baseline needs Python 3 and its standard library.

```sh
python3 count_kmers.py k12.fna.gz --k 5
```

For the checkpoint demo, open Docker Desktop on a machine with the Week 2 image `scx61-week1-node0:latest` installed. On a new lab machine, tag the course image once with `docker tag scx61-week1-node0:latest falcons-kmer-mpi:latest`. From this folder run:

```sh
bash checkpoint-demo.command
```

Docker Compose starts the **falcons-kmer-mpi** project using the included [Compose file](compose.yaml). Expand it in Docker Desktop to see **falcons-kmer-node0**, **falcons-kmer-node1**, and **falcons-kmer-node2**. Within this project's network, MPI can also address them by their service names node0, node1 and node2. Run `docker compose ps` here to see their status, or `docker compose stop` after the demo.

See [the recorded run on the Falcons cluster](checkpoint-evidence.txt) for the three hostnames, the small example and the serial/MPI comparison.

## Materials

- [Discussion guide](discussion.md)
- [Team roles and individual work files](TEAM_ROLES.md)
- [K-12 reference sequence, NCBI RefSeq NC_000913.3](https://www.ncbi.nlm.nih.gov/nuccore/NC_000913.3)

The planned extension compares k = 3, 5 and 7 to measure how the size of the frequency tables affects merge time as the rank count changes.
