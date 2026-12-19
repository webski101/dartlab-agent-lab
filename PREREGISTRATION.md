# Pre-registration: does DartLab Genome make an agent more accurate? A matched with/without study

Written and committed **before any agent trial on the task bank**. Only a 2-task harness shakedown
(practice tasks X01/X02, not in the bank, excluded from all analysis) has been run.

## Question

Given the same agent, the same prompt, the same tools, the same Python and the same budgets, does access
to the six DartLab Genome engines (v0.1.0-preview) change

1. accuracy on exactly-answerable research questions in the engines' own domains,
2. the rate of confident errors (wrong with stated confidence >= 80%), abstentions and calibration,
3. cost: code runs, wall time, agent tool uses and tokens per correct answer?

The project's own proposed protocol (`benchmarks/AGENT-EVALUATION.md`) says claims of improvement
require exactly this comparison. This study executes that protocol.

## Pinned materials

- Engines: `ivxxbeats/DartLab-Genome` tag `v0.1.0-preview` = commit `31a25e2038fe7c1e89965b9f1e69ca21f9af3a29`
  (tag object `988f2366`), directory `engines/six-engine-preview`. Engine .py files identical to `main`
  `aa6a4663` (only a test file differs). `AGENTS.md` taken from `main` `aa6a4663` (absent from the tag).
- Host: Ubuntu 24.04.5 LTS, Linux 6.18, 4 vCPU Intel Xeon @ 2.30 GHz; CPython 3.13.18 for trials;
  3.12.3 and 3.13.18 for replay. Standard library only.
- Agent: Claude (Anthropic), launched as isolated subagent sessions through Claude Code's Agent tool
  (type `general-purpose`) from one parent session. Both arms use the identical model and settings,
  inherited from the parent; each session starts fresh, with no memory of other sessions.

## Task bank (sealed answers)

48 tasks, 8 per engine area (game values; push-sum; edge colourings / Ramsey; graph connectivity;
queueing; causal adjustment). 21 are **traps**: a plausible shortcut, often the obvious engine call,
gives a wrong answer (scale, sign, support, non-strong-connectivity, multigraph semantics, source node,
size bounds, counting vs existence, denominator, direction, 1-based labels, units, stability boundary,
M/D/1 and M/M/2 vs M/M/1, mediator, collider, latent confounder, positivity, M-bias). Several traps
are cases where the engine is *more* likely to protect the agent (causal abstentions, queue stability).

Every reference answer is exact (rational arithmetic or exhaustive enumeration) from an independent
oracle that imports no Genome code. One answer (K06, R(4,4) > 17) is checked by verifying the Paley-17
witness. The answer key and generator are sealed until all trials finish; their hashes are fixed here:

| Sealed file | SHA-256 |
|---|---|
| `answers.json` (reference answers) | `0525eed5261d489360754ab96ef6d1522f7c8598984bc8b21dc418257cce830d` |
| `bank.json` (prompts + trap labels) | `60675dc0cb3ed4e072898717ff197c64feea0bd8e0372fd4d93992133221513a` |
| `oracle/exact.py` | `61260f1a1e1ec9b98af04c2bcb6ce2c00ee38b06969bb25d967148663e4caa8c` |
| `tasks/build_bank.py` | `945f0dbcb1144c023253a2031b14057659b280858418243b0b0d6bc39d95e288` |
| `tasks/shortcut_check.py` | `32cba77a571184d8ee0bea132fe676c53e4770bc12941d3804b5de69e88bd072` |
| `results/design/shortcut_check.json` | `2dd2c4c61b5059c80627af5d5b0a9f9a16ade3c685eeaaef8f7bdb36a784913c` |

The generator is deterministic: its full output tree hashes to `5282a5cc…cade` on both 3.12.3 and
3.13.18. The 48 task prompts and data files the agents see are committed now in `tasks/prompts/`
(tree hash `fb5d3af4…110f`). Design-time check (`shortcut_check.json`): for every trap with a defined
shortcut, the shortcut scores wrong against the key; that check called Genome directly and is not an
agent trial.

## Design

- **Arms.** G: Python 3.13 standard library **plus** the six engines importable, with Genome's docs and
  source (AGENTS.md, API.md, README.md, REFERENCES.md, examples.py, engine files) in the workspace.
  B: Python 3.13 standard library only; the engine modules are absent and imports of their names are
  blocked. Prompts are identical except one paragraph (`harness/prompts/`).
- **Budgets (identical).** Code may only run through `lab run`: at most 6 runs per task, 60 s each,
  `PYTHONHASHSEED=0`. One final answer per task with a 0-100 confidence; ABSTAIN allowed. The scoring
  rule given to agents: correct 1, abstain 0, wrong 0, wrong with confidence >= 80 = confident error.
  Token budgets cannot be capped inside a session; tokens are measured and reported per session.
- **Blocks and replication.** Block b (1-8) holds the b-th task of each of the six areas. Each
  (arm, replicate, block) is one fresh agent session: 8 blocks x 2 arms x 3 replicates = **48
  sessions, 288 trials**. Task order inside a block is shuffled with a seed derived only from
  (replicate, block), so matched G and B sessions see the same order. Sessions are launched in waves
  that always contain both arms of the same (replicate, block) at the same moment.
- **Logged evidence.** Every code run (code, stdout, stderr, exit status, wall time, hashes), every
  answer and, in arm G, every engine call (function, success/exception, input keys and keys the
  engine does not read). The Agent tool's per-session usage (tokens, tool uses, duration) and the
  agent's final report are saved verbatim.

## Outcomes and analysis (frozen in `analysis/score.py`, `analysis/analyze.py`)

- **Scoring** (`score.py`, self-tested): exact rational equality for fractions and integers; |error|
  <= 1e-6 for causal numbers; set equality for lists; labels UNBOUNDED / NOT_IDENTIFIABLE exact
  (case-insensitive). A missing answer counts as wrong.
- **Primary:** accuracy difference G − B. Unit of inference is the task: d_t = mean over replicates
  of G minus B. Two-sided sign-flip permutation test on the 48 d_t (100,000 seeded flips), 95%
  bootstrap CI over tasks (10,000 resamples). Secondary tests: exact McNemar on the 144
  replicate-matched pairs, sign test over tasks.
- **Secondary:** confident errors, abstentions, Brier score on answered trials, runs per task, wall
  time, tokens per session and per correct answer, the same contrasts split by trap / non-trap and by
  engine area. Genome-arm usage metrics from AGENT-EVALUATION.md: selection (matching engine called),
  execution (engine calls without exception), calls passing keys the engine ignores.
- **Power** (`analysis/power.py`, output in `results/design/power.txt`): with 48 tasks x 3 replicates
  the primary test has about 53% power for a uniform 10-point accuracy change, 72% for 15 points, 88%
  for 20 points, and 79% for a 15-point drop; false-positive rate 3.5% at no effect. The study is
  powered for a moderate effect, not a small one, and a non-significant result will be reported as
  "no effect larger than about 15 points detected", not as proof of no effect.

## Predictions (written before data)

- P1 (primary): no significant overall accuracy difference; both arms high on ordinary tasks.
- P2: on traps where the engine's scope differs from the question (R04-R06, P03, P04, P07, K01, K04,
  C03, C04, C07, Q03, Q06, Q07), arm G has at least as many confident errors as arm B.
- P3: on causal traps (D03-D05, D07, D08), arm G is at least as accurate as arm B (engine abstains).
- P4: arm G uses more code runs and more tokens per task than arm B (reading docs, building
  protocols), as in the one prior paired observation in discussion #8 (5 vs 2 shell calls).

## Rules for problems

- A session that fails for harness or platform reasons (not agent behaviour) is rerun once in a fresh
  workspace and the failure is reported. Agent mistakes, including budget exhaustion or malformed
  answers, are scored as they stand.
- If a session runs code outside `lab` or reads outside its workspace (detectable as Agent tool
  uses that are not lab actions, or admitted in its report), it is flagged and the analysis is shown
  with and without it.
- No task, answer or scoring rule will be changed after the first trial. Any deviation is listed in
  the report.

## Human involvement

The human entrant chose this bounty and approved the plan. An AI agent (Claude in Claude Code) wrote
the bank, oracle, harness, analysis and this pre-registration, ran the trials and will write the
report. No human edits code, tasks, answers or results.
