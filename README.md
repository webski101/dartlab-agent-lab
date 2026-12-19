# DartLab Genome agent lab: a matched with/without study (POIDH 1618)

Does an agent do better research with DartLab Genome `v0.1.0-preview`? 48 pre-registered exact tasks across
all six engines (21 traps), two matched agent arms, 3 replicates, 48 sessions, 288 scored trials.
Read `REPORT.md` for the findings and `PREREGISTRATION.md` for the plan committed before any trial.

- `tasks/`: the bank generator, the prompts agents saw (`prompts/`), the unsealed key (`bank/`) and the design-time trap check
- `oracle/exact.py`: independent exact references (no Genome code)
- `harness/`: the `lab` runner agents used, the arm prelude, workspace builder, frozen prompts, replay
- `analysis/`: frozen scoring and analysis, power calculation, exploratory cost contrasts
- `blockers/`: reproductions of every integration blocker and failure attribution
- `fix/`: proposed 15-line patch (tuple edges, error messages, unknown keys) and the patched engines
- `results/`: raw logs per session, final agent reports, usage, analysis outputs on 3.12 and 3.13, replays

Reproduce (standard library only, CPython 3.12 and 3.13, about 80 s):

    sh fetch_engine.sh
    sh run_all.sh

The engines are third-party code. They are cloned into `_engine/` and run only as the agents ran them.
