#!/usr/bin/env bash
# Full replication. ~1 minute on two cores.
set -euo pipefail
cd "$(dirname "$0")"

echo "== 1. build =="
make -s clean && make -s

echo
echo "== 2. distributions (prep.py) =="
python3 prep.py --xlsx "${XLSX:-RawData.xlsx}"

echo
echo "== 3. check C tests against scipy (check_tests.py) =="
python3 check_tests.py

echo
echo "== 4. tied-median degeneracy on real data (degen.py) =="
python3 degen.py --xlsx "${XLSX:-RawData.xlsx}"

echo "== 5. type I error and power (sim) =="
OMP_NUM_THREADS="${OMP_NUM_THREADS:-2}" ./sim "${NSIM:-4000}" "${NBOOT:-1000}"

echo "== 6. does a Hodges-Lehmann statistic fix it? (hl) =="
OMP_NUM_THREADS="${OMP_NUM_THREADS:-2}" ./hl "${NSIM_HL:-1500}" "${NBOOT:-1000}"

echo "wrote results.csv and results_hl.csv"
