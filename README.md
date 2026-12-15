# Falcons K-mer Counter

How does MPI affect the time it takes to count every overlapping word of length k in a DNA sequence? The Falcons team tested a 4,641,652-base E. coli K-12 record on three Docker containers sharing one physical host. [Input source and checksum](data/SOURCE.md) · [Team roles](TEAM_ROLES.md)

[Download the final presentation (PDF)](slides/Falcons-Kmer-Final.pdf)

## Run the final demo

Open Docker Desktop on a machine with the course image installed. If the image still has its original course name, tag it once.

```sh
docker tag scx61-week1-node0:latest falcons-kmer-mpi:latest
```

In the repository root run:

```sh
bash demo.command
```

The launcher starts the three Compose services, runs the tests, shows a two-rank hand-counted example and a three-rank case with a single window, then compares the full MPI result with the serial reference. The final example uses one MPI rank per container. The checkpoint launcher also opens this demo. Use `docker compose stop` to stop the containers after the run. [Final demo output](results/final-demo.log)

## Reproduce the performance measurements

```sh
bash benchmarks/run_benchmarks.command
python3 benchmarks/plot_timings.py
```

The chart command requires Matplotlib on the host. The benchmark takes one warm-up and three measured trials for each setting, using k = 3, 5 and 7 with serial and MPI at 1, 2 and 3 ranks. Both launchers call the team's final counter in `src/mpi_count.py`. The raw timings exclude file loading, process startup and validation. [Method](benchmarks/README.md) · [Raw times](results/timings.csv) · [Root merge times](results/merge_times.csv) · [Medians and speedup](results/summary.csv) · [Chart](results/timings.png)

Two ranks reached 1.00× the serial speed at k = 5 and 0.87× at k = 7. Three ranks reached 2.87× at k = 5. One possible explanation is CPU binding: because the containers share a host, two ranks could have used the same physical core. The recorded runs did not measure binding, so this explanation remains unverified. [Unit test log](results/tests.log)

The [earlier review](results/prior-review/) preserves the measurements taken on commit d983a1a, including the original launcher failure. That launcher addressed containers by their old names. The final scripts use the Compose service name on the host and the service hostnames inside MPI. [Current cluster configuration](compose.yaml)
