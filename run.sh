#!/bin/bash
#gcc -Wall epiplatvs.c -o epi -lm
set -e
mv *_trajectory trajectory 

SCENARIO="$1" 
SEED="$2" 
PHASE="$3" 
MUTATION="$4"
PLAB="$5" 
PLAC="$6"
REC2NEW="$7" 
REC2="$8"
Np0="$9"
REPS2="${10}"
rec1="${11}"
x="${12}"

echo "SCENARIO: $SCENARIO"
echo "SEED: $SEED"
echo "PHASE: $PHASE"
echo "MUTATION: $MUTATION"
echo "PLAB: $PLAB"
echo "PLAC: $PLAC"
echo "REC2NEW: $REC2NEW"
echo "REC2: $REC2"
echo "Np0: $Np0"
echo "REPS2: $REPS2"
echo "rec1: $rec1"
echo "x: $x"
        
epi "$SCENARIO" "$SEED" "$PHASE" "$MUTATION" "$PLAB" "$PLAC" "$REC2NEW" "$REC2" "$Np0" "$REPS2" "$rec1" "$x"

rm trajectory