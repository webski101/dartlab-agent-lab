#!/bin/sh
# One command: rebuild and verify the sealed bank, rescore all 288 trials, replay all 230 agent code runs,
# reproduce every blocker and test the proposed patch, on CPython 3.12 and 3.13. Standard library only.
# Usage: sh fetch_engine.sh && sh run_all.sh        (writes ./_check/ and prints one combined hash)
set -e
E=_engine/engines/six-engine-preview
OUT=_check
mkdir -p $OUT
for PY in python3.12 python3.13; do
  rm -rf $OUT/bank_$PY && mkdir -p $OUT/bank_$PY
  $PY -I tasks/build_bank.py $OUT/bank_$PY > /dev/null
  cmp $OUT/bank_$PY/answers.json tasks/bank/answers.json
  cmp $OUT/bank_$PY/bank.json tasks/bank/bank.json
  $PY -I analysis/score.py
  $PY -I analysis/analyze.py results/runs tasks/bank/bank.json tasks/bank/answers.json results/agent_usage.jsonl $OUT/$PY > $OUT/$PY.analysis.txt
  $PY -I analysis/cost_extra.py results/agent_usage.jsonl results/runs $OUT/$PY/cost_extra.json > /dev/null
  $PY -I blockers/probes.py $E $OUT/$PY/probes.json > /dev/null
  $PY -I blockers/attribution.py results/runs results/reports $OUT/$PY/attribution.json > /dev/null
  python3 -I harness/replay.py results/runs /usr/bin/$PY tasks/prompts $E $OUT/$PY/replay.json
done
rm -rf $OUT/patched && python3 -I fix/make_patch.py $E $OUT/patched $OUT/strict-inputs.patch
cmp $OUT/strict-inputs.patch fix/strict-inputs.patch
python3 -I harness/replay.py results/runs /usr/bin/python3.13 tasks/prompts $OUT/patched $OUT/replay_patched.json
for PY in python3.12 python3.13; do cmp $OUT/$PY/summary.json results/py3.13/summary.json; cmp $OUT/$PY/trials.csv results/py3.13/trials.csv; done
cat $OUT/python3.13/summary.json $OUT/python3.13/trials.csv $OUT/python3.13/cost_extra.json $OUT/python3.13/attribution.json $OUT/python3.13/probes.json | sha256sum
