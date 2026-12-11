# OSPool Setup: How To Run High Throughput Simulations On OSPool

1) Orientation to HTC, make an account for access, and roadmap: https://portal.osg-htc.org/documentation/overview/account_setup/registration-and-login/

2) More tutorials under 'Materials'. If you attend the OSG School, they walk us through these materials: https://osg-htc.org/school-2026/

3) This page has a lot of helpful examples: https://portal.osg-htc.org/documentation/

4) Support via email at support@osg-htc.org, or virtual hours usually offered weekly are great!: https://portal.osg-htc.org/documentation/support_and_training/support/getting-help-from-RCFs/. You can sign up to be on the mailing list because they offer new training all the time and have a great team of facilitators

5) Below, I'll share how my files are set up specifically for my MS Thesis "The Evolution of Regulatory Architectures Underlying Phenotypic Plasticity." This will vary depending on your code, but the overall format should be similar. If you run into issues, you can contact me at shwetaagarwal@unm.edu or reach out to OSG support at support@osg-htc.org

6) Note that OSPool services are not private and your data can be accessed by other people (doesn't work for medical data etc)

7) Only part of the epiplatvs.c code is included to show setup for arguments. Trajectory files are not included

# EpiPla — Simulation Sweep

Runs `epiplatvs.c` many times with different parameters using HTCondor on OSPool. Instead of running one job on your laptop, HTCondor runs 10,000+ jobs in parallel across a shared computing pool, each inside a container so the environment is consistent

## Files

- **`epiplatvs.c`** is the C program, or simulation code. My setup takes 12 arguments in this order — scenario, seed, PHASE, mu, plab, plac, rec2new, rec2, Np0, REPS2, rec1, and x. It also reads in a file named `trajectory`, which holds a sine function the simulation uses while it runs

- **`epipla.def`** is the recipe used to build the container that the simulation runs inside. It installs gcc, then compiles `epiplatvs.c` into a binary at `/opt/epipla/epi`. You build it with:
  ```bash
  apptainer build epiplatvs_runs_epi_v2_4Jul_2026.sif epipla.def
  ```
  Note: you need to rebuild the container any time you change `epiplatvs.c`

- **`run.sh`** is the script that each individual job actually runs. It renames that job's trajectory file (for example, `P8_trajectory`) to the fixed name `trajectory` so `epiplatvs.c` can find it, calls `epi` with the 12 arguments, and then cleans up afterward

- **`epipla.sub`** is the main HTCondor submit file. It tells HTCondor to (1) use `run.sh` as the job, (2) to run it inside the container, (3) to transfer in the correct trajectory file for each job based on that job's PHASE value, (4) to rename each job's output according to its own parameters (this is how I wanted it set up, but you can change it as needed- line 12: transfer_output_remaps), and (5) to queue one job for every row in `parameters.csv`

- **`generate_parameters.py`** includes the code that creates all the paramaters (I generally use Claude for support to code this)

- **`parameters.csv`** holds the parameter values for the whole sweep, with one row per job. Each row lists the values- scenario, seed, PHASE, mu, plab, plac, rec2new, rec2, Np0, REPS2, rec1, and x. It is best practice not to hard code any varying parameters and read them in as arguments, even if you don't expect to change it at all. The header/title row needs to be removed after parameters file is setup

- **`P8_trajectory`, `P20_trajectory`,** and the other similarly named files are the trajectory files the simulation uses. The epipla.sub file transfers in the trajectory file matching each job's PHASE value, and run.sh renames it to `trajectory` for that run

## Generating `parameters.csv` with Python

Hand-writing 10,000+ rows isn't practical and will result in errors. I use a python script that creates the parameters. Plan out your runs so that each row takes roughly 2 hours to run. For epiplatvs.c, I split my jobs into 20 seeds and averaged the results between them. The OSG support team highly recommend keeping individual runs below the 2 hour time limit

A python script (simple example below) can be written to build a CSV by looping over whatever parameter(s) you want to sweep, keeping fixed values fixed, and writing one row per combination in the exact column order `epipla.sub` expects (no header row):

```python
import csv

SEED, PHASE, MU, PLAB, Np0, REPS2, REC1, x = -1000, 8, 0.5, 1.5, 10000, 1000, 0.01, 0

rec2new_values = [round(0.01 * i, 2) for i in range(1, 51)]  # 0.01 ... 0.50

rows = []
for rec2new in rec2new_values:
    rows.append(["P8_1", SEED, PHASE, MU, PLAB, 0, rec2new, 0, Np0, REPS2, REC1, x])
    rows.append(["P8_2", SEED, PHASE, MU, PLAB, 0, 0, rec2new, Np0, REPS2, REC1, x])

with open("parameters.csv", "w", newline="") as f:
    csv.writer(f).writerows(rows)
```

## Parsing results with Python

Once jobs finish and outputs are collected under the folder structure `epiplatvs_runs/...` (see "Transferring results" below), use another python script that will extract all the data and average between the seeds — otherwise there's a lot of data to sort through

## Building the container on OSPool

Rebuild the container every time `epiplatvs.c` changes- the container is a snapshot and won't pick up new code on its own

1. Set up temp/cache directories before running Apptainer (do this once per session):
   ```bash
   mkdir -p $HOME/tmp
   export TMPDIR=$HOME/tmp
   export APPTAINER_TMPDIR=$HOME/tmp
   export APPTAINER_CACHEDIR=$HOME/tmp
   ```
2. Build the container from `epipla.def`, giving it a unique, descriptive name each time (include a version and date so old cached copies never get confused with new ones):
   ```bash
   apptainer build epiplatvs_runs_epi_v2_4Jul_2026.sif epipla.def
   ```
3. Move the built `.sif` file to the shared data path:
   ```bash
   mv epiplatvs_runs_epi_v2_4Jul_2026.sif /ospool/ap40/data/shweta.agarwal/
   ```
   This path (`/ospool/ap40/data/shweta.agarwal/`) is also where old `.sif` files accumulate- go there to clean up old and unused files
4. Update `container_image` in `epipla.sub` to point at the new `.sif` filename.

## Running the jobs

```bash
apptainer build epi.sif epipla.def     # 1. build container
condor_submit epipla.sub               # 2. submit the jobs
condor_q or condor_watch_q             # 3. check status summary or in real time
```

## Useful commands

**Submitting and monitoring:**
```bash
condor_submit epipla.sub      # submit the sweep
condor_watch_q                # live-updating view of job status
condor_q                      # quick summary of jobs
condor_q -held                # list held (failed) jobs
```

**Managing jobs:**
```bash
condor_rm shweta.agarwal       # remove only all your own queued/running jobs (careful not to remove everybody's jobs)
condor_release -all            # sometimes jobs get held even if everything is coded correctly and they just need to be released. this command will release and re-queue all held jobs
```

**Cleaning up log files:**
```bash
rm *.log *.err *.out                                          # remove all (do so cautiously)
find . -maxdepth 1 -name "*.err" -type f -empty -delete        # remove only empty .err files
find . -maxdepth 1 -name "*.out" -type f -delete               # remove .out files (these restate parameters per run. it is usually safe to delete these but if some of your runs show an error in the .err file, the corresponding .out file will tell you which parameter combinations failed)
```

**Transferring results to your local machine:**

Tar up your output files/directories into one archive, then sftp it. Without tarring, files take a very long time to copy:

```bash
tar -cvzf <compressed_filename> <files_or_directories>
# example:
tar -cvzf global_rec_runs.tar.gz global_rec_runs

# to untar later:
tar -xvzf global_rec_runs.tar.gz
```
