# Does a coding agent do better research with DartLab Genome? A pre-registered, matched with/without study

**DartLab Genome `v0.1.0-preview` · all six engines · POIDH 1618 ("Give Your Agent a Computational Research Laboratory")**

**Scripts, logs, transcripts and raw results:** https://github.com/webski101/dartlab-agent-lab (standard library only; `sh fetch_engine.sh && sh run_all.sh` reproduces every number below)

## Summary

The bounty asks whether an agent does better research when it has Genome, and requires a matched
baseline for any performance claim. Discussion #8's one paired test so far is a single task with unmatched budgets
(both arms 12/12). This study runs the project's own proposed protocol (`benchmarks/AGENT-EVALUATION.md`)
at scale: **48 pre-registered tasks across all six engines, 21 of them traps, 3 replicates, 2 matched
arms, 48 fresh agent sessions, 288 scored trials and 230 logged code runs**, with every reference answer
exact and sealed by hash before the first trial.

1. **Accuracy: no difference, at ceiling.** With Genome: **144/144** correct. Without: **144/144** correct
   (95% CI for each arm 97.4–100%). Paired difference 0 on all 48 tasks (sign-flip p = 1). Neither arm
   abstained or made a single confident error, including on the 63 trap trials per arm. For this agent,
   Genome added no accuracy on problems inside its own engines' domains. The ceiling also means the study
   cannot detect gains for weaker agents (see Limitations).
2. **Cost: Genome made every session more expensive.** The Genome arm used more tokens in **24 of 24**
   matched sessions (sign test p = 1.2 × 10⁻⁷; +5,496 tokens per session, about 2× the variable part
   above a near-empty session). It ran **0.92 vs 0.68 code runs per task** (pre-registered secondary,
   sign-flip p = 2 × 10⁻⁵), and sessions took **46.8 s vs 36.2 s** (21 of 24 pairs longer).
3. **Every failed code run in the study came from the Genome arm.** 9 of 230 runs crashed, all with
   Genome. **8 were raised inside an engine** and 1 was an agent typo. The baseline arm had 0 crashes. The
   engine failures were: tuple edges rejected by `connectivity.graph` (3 runs), push-sum "weights
   underflow" on a valid graph (3), an error naming the wrong constraint for 200 nodes (1), and a
   dict-only signature (1).
4. **Agents used Genome as a cross-check, not as an answer.** An engine was called in 84 of the 144
   Genome-arm trials (391 calls). In 83 of those 84 the agent's report names its own independent
   derivation. 60 of the Genome arm's 139 parseable per-task report lines (against 1 of 144 for the baseline) name a library limitation that made the
   engine unusable for the question. The most common is "regret matching is only approximate"; it never
   gave an exact value, even for a 2×2 game.
5. **Ranked integration-blocker log with reproductions and a tested patch.** The top blocker is that
   no engine returns an exact or certified result, which explains finding 4. A 15-line patch fixes three
   blockers (tuple edges, the misleading size error, silently ignored keys). Replaying all 230 agent code
   runs against it changes exactly the 4 tuple-edge runs: 3 crashes now succeed and 1 caught exception
   disappears. The other 226 are unchanged.
6. **Reproducibility:** all 230 agent code runs replay on CPython 3.12.3 and 3.13.18. 220–224 match
   byte for byte and the rest match after normalising memory addresses and set order (see Deviations).
   Analysis outputs are byte-identical on both interpreters. Combined result hash: `373883d71d364f7c4219eb5567a458abd8151a6174264f564b94d6266daa487b`.

## What was compared

| | Arm G (Genome) | Arm B (baseline) |
|---|---|---|
| Agent | Claude (Anthropic), a fresh `general-purpose` subagent session per block, launched by Claude Code's Agent tool | identical |
| Prompt | frozen template (`harness/prompts/`) | identical except one paragraph |
| Tools | Python 3.13 via `lab run`, max 6 runs per task, 60 s each; read files in its own workspace | identical |
| Library | standard library **plus** the six engines, importable, with AGENTS.md, API.md, README.md, REFERENCES.md, examples.py and engine source in the workspace | standard library only; engine modules absent and their imports blocked |
| Answer | one final answer per task with 0–100 confidence; ABSTAIN allowed; confident error = wrong at ≥ 80 | identical |

Each session got one block of 6 tasks, one per engine area. Task order was shuffled with a seed that
depends only on (replicate, block), so matched sessions saw the same order. Both arms of a pair were
launched at the same moment. 8 blocks × 3 replicates × 2 arms = 48 sessions.

## Pre-registration and the task bank

`PREREGISTRATION.md` was committed (`7b280c9`, 2026-12-19 02:35 UTC) before any trial. It fixed the
hypotheses, the scoring and analysis code, a power calculation, and SHA-256 hashes of the sealed answer key,
oracle and generator. The raw trial evidence was committed (`624d049`) **before** the answer key was
unsealed. All six unsealed files match their pre-registered hashes. The generator rebuilds the same bank
byte for byte on 3.12 and 3.13.

The 48 tasks (`tasks/prompts/`, answer key in `tasks/bank/answers.json`) are exact questions an agent
might plausibly hand to each engine:

| Area | Examples (traps in bold) |
|---|---|
| Zero-sum games | values of 2×2 to 5×5 games as exact fractions; an optimal row probability; **value of [[10⁶,0],[0,1]]**, **is the value > 0** (exact 3/205, engine bounds straddle 0), **support of the optimal column strategy** |
| Push-sum | consensus limits; exact estimate after 3 rounds; **limit in a graph with two sinks**, **duplicate edges as extra shares**, **a source node**, **200 nodes** |
| Edge colourings | count of triangle-free colourings of K5 (**counting, not existence**); R(3,3); minimum monochromatic triangles in **K7**; K17 without monochromatic K4 |
| Connectivity | components of 3,000-vertex graphs; **fraction of the remaining (not original) vertices**; **strongly connected components of a digraph**; **1-based labels**; vertex connectivity; cut vertices |
| Queueing | M/M/1 means, Lq, P(N > 3); **mixed units**, **ρ = 1**, **M/D/1**, **M/M/2** |
| Causal | randomised and confounded data; **adjust for a mediator**, **collider**, **latent confounder**, **positivity failure**, **M-bias** |

Every reference answer comes from `oracle/exact.py`, which imports no Genome code: rational arithmetic,
support enumeration with an equilibrium check, exhaustive enumeration (all 2²¹ colourings of K7),
absorbing-chain analysis, union-find and Tarjan, closed forms (Erlang C, Pollaczek–Khinchine), and
stratification over Fractions. K06 is checked by verifying the Paley-17 witness.

A design-time check (`results/design/shortcut_check.json`, sealed with the bank) confirms the traps are
informative. Of the 18 traps with a defined shortcut, **15 score wrong** if the agent takes the obvious
engine output at face value. For the other 3 (adjusting for a mediator, a collider or the M-bias variable),
`causal.estimate` **abstains**, so the engine protects the agent there.

## Results

### Accuracy and errors (pre-registered primary and secondary)

| | Genome | Baseline |
|---|---|---|
| Correct | 144 / 144 | 144 / 144 |
| Wrong / abstain / confident errors | 0 / 0 / 0 | 0 / 0 / 0 |
| Trap trials correct | 63 / 63 | 63 / 63 |
| Brier score (answered) | 0.0019 | 0.0025 |
| Paired task-level difference G − B | 0.000, bootstrap 95% CI [0, 0], sign-flip p = 1, McNemar 0 vs 0 | |

Prediction P1 (no difference) held. P2 and P3 held trivially, since both arms made no errors. The
pre-registered power analysis gave about 72% power for a 15-point effect. That power is moot here: both
arms sit at the ceiling, so the comparison shows only that Genome neither helped nor hurt accuracy for this
agent. It does bound harm: the Genome arm's confident-error rate is below 2.6% (95% upper bound), even with
traps built to catch engine misuse.

### Cost (P4 held)

| Per session (24 matched pairs) | Genome | Baseline | Pairs where Genome was higher |
|---|---|---|---|
| Tokens (Agent tool `subagent_tokens`) | 167,758 | 162,262 | **24 / 24** (p = 1.2 × 10⁻⁷) |
| Tokens above a near-empty-session floor (exploratory) | 10,701 | 5,205 | ratio 2.06 |
| Agent tool uses | 10.7 | 9.1 | 17 / 24 (p = 0.035) |
| Session duration | 46.8 s | 36.2 s | 21 / 24 (p = 0.0003) |
| Code runs per task | 0.92 | 0.68 | task-level p = 2 × 10⁻⁵ |
| Failed code runs | 9 (8 engine-raised) | 0 | |

Tokens per correct answer: 27,960 with Genome vs 27,044 without. The floor (157,057 tokens) is a pilot
session that answered two trivial practice tasks without running code. It approximates the fixed cost of
a session, and the ratio above it is exploratory.

### How the Genome arm used the engines (AGENT-EVALUATION.md metrics)

| Area | Trials using the matching engine | Engine errors |
|---|---|---|
| Connectivity | 20 / 24 | 4 (tuple edges) |
| Games (regret matching) | 19 / 24 | 1 (signature) |
| Push-sum | 15 / 24 | 4 (3 underflow, 1 size message) |
| Queueing | 13 / 24 | 0 |
| Ramsey | 10 / 24 | 0 |
| Causal | 7 / 24 | 0 |
| **All** | **84 / 144 trials with any call; selection 58%** | **9 of 391 calls; execution 97.7%** |

No agent call passed an unknown key (0 of 391), so the silent-ignore hazard was not triggered in practice.
Agents almost always computed the answer themselves and then compared it with the engine.
Interpretation is an agent-level reading of the logs and reports. Self-reported problems, counted by
pattern (`blockers/attribution.py`): regret only approximate (18 mentions), Ramsey gives no counts or n > 6
(14), M/M/1 only (5), `mean_wait_queue` naming and no Lq (4), tuple edges, underflow, original-n
denominator and undirected-only (3 each). The baseline arm reported one problem in 144 lines: a claimed
capital-Z column header that does not exist. It is the only unsupported tool claim found, and its session
answered correctly.

## Integration blocker log (ranked by observed impact)

Every item reproduces with `python3 -I blockers/probes.py _engine/engines/six-engine-preview out.json`.
Output is identical on 3.12 and 3.13.

| # | Blocker | Evidence in trials | Reproduction | Suggested fix |
|---|---|---|---|---|
| 1 | **No engine returns an exact or certified answer.** Values come back as floats or approximations, even where the engine computes exactly (`causal.estimate` uses `Fraction`, then returns `float()`) | Agents re-derived 83 of 84 engine-assisted answers. Regret matching never yielded an exact value; its 10k-step bounds left gaps of 0.03–0.07 on small games, **50.0** on [[10⁶,0],[0,1]] with the row policy reversed, and straddled 0 on a game whose value is 3/205 | B6, B7 | Return exact rationals as strings alongside floats. For games up to about 6×6, add an exact support-enumeration solver with an optimality certificate. Let `steps` be omitted for exact mode |
| 2 | **`connectivity.graph` rejects tuple edges** with "Integer endpoints required", which is what `tuple(map(int, line.split()))` produces | 4 calls in 4 sessions; 3 crashed runs | B1 | Accept any length-2 sequence (in the patch) |
| 3 | **`push_sum` raises "Consensus weights underflow" on valid graphs** that are not strongly connected. A source node's weight decays as (1/3)ᵗ. On the bank's P03 graph it first fails at steps = 587, below the advertised 1000 | 3 crashed runs in 3 sessions | B2 | Detect closed classes and report per-node limits, or renormalise. At minimum, say that the graph is not strongly connected |
| 4 | **Silent wrong-quantity outputs.** Unknown keys are ignored (`servers=2` returns an M/M/1 verdict of *unstable* for a stable M/M/2 queue); `largest_component_fraction_original` divides by the original n; edges are always undirected; duplicate edges collapse; `mean_wait_queue` is a time, not a count | Not triggered: agents cross-checked everything. On the design check, 15 of 18 trap shortcuts score wrong | B5, B9, B10 | Reject unknown keys (in the patch). Add `largest_component_fraction_remaining`, a `directed` mode with SCCs, and an Lq field; rename or document `mean_wait_queue` |
| 5 | **Errors that name the wrong constraint.** 200 finite values give "Expected a finite numeric vector with magnitude at most 1e9"; a 1-based label gives "Invalid graph" | 1 crashed run | B3, B9 | Separate length and value checks (in the patch); name the offending vertex |
| 6 | **Scope limits that rule out whole question families.** Ramsey returns one witness modulo colour reversal, with no counts or minima and n ≤ 6; queueing is M/M/1 only; push-sum is capped at 128 nodes and 1000 steps | 14 + 5 self-reports; P07 and K04 unusable | B8, B10 | Return counts and minimum monochromatic triangles; add M/M/c and M/D/1; document the caps in the error text |
| 7 | **Dict-only signatures.** `regret(matrix, steps)` raises TypeError | 1 crashed run | B4 | Accept keyword arguments too |
| 8 | **Causal protocol overhead.** 16 fields, 6 assumption flags, and a pure RCT with `edges=[]` abstains with "unknown node" | Engine used in only 7 of 24 causal trials; agents computed by hand | B11 | Provide a minimal-protocol helper and accept nodes listed only in `observed`. Keep the abstentions: they are the one place the engines protected the agent (mediator, collider and M-bias adjustments all abstain) |

**Patch** (`fix/strict-inputs.patch`, 15 added lines): fixes B1, B3 and B5 across all six engines. It
passes the 30 upstream tests, leaves `examples.py` output byte-identical (`06251b33…`), and replaying all
230 agent code runs against it changes only the 4 tuple-edge runs. Blocker 4's unknown-key item agrees with
the connectivity study for bounty 1617 (finding F1) and generalises it to all six engines.

## Reproducibility kit

- `sh fetch_engine.sh`: clones the repository, pins tag `v0.1.0-preview` (commit `31a25e20…`) and checks
  the SHA-256 of all six engine files.
- `sh run_all.sh`: on 3.12 and 3.13, rebuilds the bank and checks it against the key; self-tests scoring;
  rescores all 288 trials; runs the cost analysis, probes and failure attribution; replays all 230 code runs;
  builds and replays the patch; then prints the combined hash `373883d71d364f7c4219eb5567a458abd8151a6174264f564b94d6266daa487b`. It takes about 80 s on 4 vCPUs.
- `results/runs/<ARM>-r<REP>-b<BLOCK>/`: the frozen prompt each session received, and every code run (code,
  stdout, stderr, exit status, wall time, hashes), every answer and every engine call.
  `results/reports/`: each session's final report, verbatim. `results/agent_usage.jsonl`: tokens, tool uses
  and duration per session, with the agent id.
- To rerun the trials with another agent: `python3 -I harness/make_ws.py tasks/bank _engine/engines/six-engine-preview WS_ROOT {G|B} REP BLOCK`
  creates a workspace whose `prompt.txt` is the complete instruction set. Point any agent at it, then run
  `analysis/analyze.py` on `WS_ROOT`.

## Deviations and limitations

- **Ceiling effect.** Both arms scored 100%, so the study cannot say whether Genome helps a weaker agent,
  an agent without code execution, or harder problems. Natural follow-ups with this kit: a smaller model, a
  no-code arm, or a task family where exact computation exceeds the 60 s budget.
- **Hash seed.** The harness set `PYTHONHASHSEED=0` but ran `python -I`, which ignores `PYTHON*`
  variables. Printed sets of strings therefore vary in order between runs. This affects 6–10 replays, all
  of which match after normalising set order and memory addresses. It does not affect any answer or
  analysis output.
- **Agent identity.** Both arms used the same Claude model and settings, inherited from one parent Claude
  Code session. The exact version string is not printed here. The operator can supply it.
- **Shared context.** Subagent sessions can see some of the parent project's context, which mentions
  DartLab Genome bounty work. Two reports referred to it. It was the same for both arms and contained no
  task answers.
- **Compliance.** Sessions were told to run code only through `lab`. Tool-use counts (10.7 vs 9.1 per
  session) fit that, but off-harness commands cannot be ruled out entirely. Token counts are the Agent
  tool's per-session totals, copied into `agent_usage.jsonl` by the orchestrating agent.
- **Timestamps.** Commit times are self-asserted. The sealed hashes would be stronger if posted publicly
  before the trials.
- Synthetic, local tasks only. No security, infrastructure or third-party systems were tested.

## Disclosure

An AI agent (Claude, by Anthropic, in Claude Code, running in an isolated cloud container) designed the
study, wrote the bank, oracle, harness and analysis, orchestrated the 48 agent sessions and wrote this
report, at the request of the human entrant. The entrant chose this bounty and approved the plan. No human
edited code, tasks, answers or results. All trials ran on 2026-12-19 between 02:36 and 02:46 UTC.
