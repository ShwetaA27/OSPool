import pandas as pd

# Constants
Np0 = 10000      # initial population size
REPS2 = 1000     # number of replicates
rec1 = 0.01      # recombination parameter (fixed)

# These are the values we loop over to build the sweep.
seeds = [-1000, -1003, -1006, -1009, -1012, -1015, -1018, -1021, -1024, -1027,
         -1030, -1033, -1036, -1039, -1042, -1045, -1048, -1051, -1054, -1057]
# 20 different seeds, so each parameter combo gets run 20 times and can be averaged later

P_values = [8, 20, 60, 120, 1000]
# PHASE values/rate of change of environment — each one corresponds to a P<value>_trajectory input file 
# (P8_trajectory, P20_trajectory, etc.) that the simulation reads from

plab_value = 1.0
plac_value = 1.0
# Held fixed for this sweep, but pulled out as named variables so they're
# easy to change later without editing the loop itself

rec_values = [round(x * 0.01, 2) for x in range(1, 51)]
# The recombination values we're sweeping- 50 steps from 0.01 to 0.50.

x_values = [0.1, 0.2, 0.3, 0.4, 0.5]
# The x parameter values we're sweeping alongside everything else

# Generate rows
# For every combination of P, seed, rec, and x, we create two rows:
# one for scenario "_1" (varying rec2new, holding rec2 at 0) and one for
# scenario "_2" (varying rec2 instead, holding rec2new at 0).
rows = []
for P in P_values:
    for seed in seeds:
        for rec in rec_values:
            for x in x_values:
                scenario_1 = f'P{P}_1'
                scenario_2 = f'P{P}_2'
                # scenario_1 row: rec2new = rec, rec2 = 0
                rows.append([scenario_1, seed, P, 0.5, plab_value, plac_value, rec, 0.00, 1, Np0, REPS2, rec1, x])
                # scenario_2 row: rec2new = 0, rec2 = rec
                rows.append([scenario_2, seed, P, 0.5, plab_value, plac_value, 0.00, rec, 1, Np0, REPS2, rec1, x])

# Create DataFrame
# Column order here matches the order values are appended above- this
# needs to line up with what epipla.sub/run.sh/epiplatvs.c expect.
columns = [
    "Scenario/Runs", "Seeds", "P", "mu", "plab", "plac",
    "rec2new", "rec2", "set", "Np0", "REPS2", "rec1", "x"
]
df = pd.DataFrame(rows, columns=columns)

# Save to CSV
# No header needed for HTCondor's "queue ... from file", but keeping one
# here makes the file easier to check. I remove the "set" column and the header before starting the runs
df.to_csv("parameters.csv", index=False)

print(f"✅ Generated {len(df)} rows and saved to 'parameter_set_plab_1.5_plac0_mu0.5.csv'.")
