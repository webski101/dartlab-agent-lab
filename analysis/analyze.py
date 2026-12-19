"""Frozen analysis (pre-registered). Deterministic: fixed seeds, sorted output, no clock.

Usage: python3 -I analysis/analyze.py RUNS_ROOT BANK_JSON ANSWERS_JSON USAGE_JSONL OUT_DIR
  RUNS_ROOT    directory holding the workspaces <ARM>-r<REP>-b<BLOCK>/
  USAGE_JSONL  one line per workspace: {"ws": ..., "subagent_tokens": int, "tool_uses": int, "duration_ms": int}
Writes OUT_DIR/trials.csv, OUT_DIR/summary.json and prints the headline table.
"""
import csv, json, math, os, random, sys
from collections import defaultdict
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from score import score

runs_root, bank_p, ans_p, usage_p, out = sys.argv[1:6]
BANK = {t['id']: t for t in json.load(open(bank_p))}
ANS = json.load(open(ans_p))
USAGE = {u['ws']: u for u in map(json.loads, open(usage_p))} if os.path.exists(usage_p) else {}
AREA_MODULE = {'regret': 'regret_matching', 'push_sum': 'push_sum', 'ramsey': 'ramsey', 'connectivity': 'connectivity',
               'queue': 'queue_mm1', 'causal': 'causal'}
CONF_ERR = 80


def jl(p):
    return [json.loads(l) for l in open(p)] if os.path.exists(p) else []


def r6(x):
    return None if x is None else round(x, 6)


trials, ws_info = [], {}
for ws in sorted(os.listdir(runs_root)):
    d = os.path.join(runs_root, ws)
    if not os.path.isdir(d) or not os.path.exists(os.path.join(d, 'config.json')):
        continue
    cfg = json.load(open(os.path.join(d, 'config.json')))
    log, answers, calls = jl(os.path.join(d, 'log.jsonl')), jl(os.path.join(d, 'answers.jsonl')), jl(os.path.join(d, 'engine_calls.jsonl'))
    ws_info[ws] = dict(arm=cfg['arm'], rep=cfg['rep'], block=cfg['block'],
                       lab_actions=len(log) + len(answers), **{k: USAGE.get(ws, {}).get(k) for k in ('subagent_tokens', 'tool_uses', 'duration_ms')})
    for tid in cfg['tasks']:
        a = next((x for x in answers if x['task'] == tid), None)
        runs = [r for r in log if r['task'] == tid and r['kind'] == 'run']
        c = [x for x in calls if x['task'] == tid]
        outcome = score(a['value'], ANS[tid]) if a else 'missing'
        mods = sorted({x['func'].split('.')[0] for x in c})
        trials.append(dict(ws=ws, arm=cfg['arm'], rep=cfg['rep'], block=cfg['block'], task=tid, area=BANK[tid]['engine'],
                           trap=BANK[tid]['trap'], value=a['value'] if a else None, confidence=a['confidence'] if a else None,
                           outcome=outcome, correct=int(outcome == 'correct'),
                           confident_error=int(outcome in ('wrong', 'missing') and a is not None and a['confidence'] >= CONF_ERR),
                           abstain=int(outcome == 'abstain'), runs=len(runs), run_errors=sum(r['rc'] != 0 for r in runs),
                           wall_s=round(sum(r['wall_s'] for r in runs), 3), engine_calls=len(c),
                           engine_call_errors=sum(not x['ok'] for x in c), engine_modules=';'.join(mods),
                           matching_engine_used=int(AREA_MODULE[BANK[tid]['engine']] in mods),
                           unknown_key_calls=sum(bool(x.get('unknown_keys')) for x in c)))

os.makedirs(out, exist_ok=True)
with open(os.path.join(out, 'trials.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(trials[0].keys()))
    w.writeheader()
    w.writerows(sorted(trials, key=lambda t: (t['arm'], t['rep'], t['task'])))


def wilson(k, n, z=1.959964):
    if n == 0:
        return None
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [r6(c - h), r6(c + h)]


def arm_stats(ts):
    n = len(ts)
    k = sum(t['correct'] for t in ts)
    answered = [t for t in ts if t['outcome'] in ('correct', 'wrong')]
    brier = sum((t['confidence'] / 100 - t['correct']) ** 2 for t in answered) / len(answered) if answered else None
    return dict(n=n, correct=k, accuracy=r6(k / n) if n else None, accuracy_ci95=wilson(k, n),
                wrong=sum(t['outcome'] == 'wrong' for t in ts), missing=sum(t['outcome'] == 'missing' for t in ts),
                abstain=sum(t['abstain'] for t in ts), confident_errors=sum(t['confident_error'] for t in ts),
                confident_error_rate=r6(sum(t['confident_error'] for t in ts) / n) if n else None,
                brier_answered=r6(brier), mean_runs=r6(sum(t['runs'] for t in ts) / n) if n else None,
                mean_wall_s=r6(sum(t['wall_s'] for t in ts) / n) if n else None)


def paired(ts, metric='correct', seed=1618):
    by = defaultdict(lambda: {'G': [], 'B': []})
    for t in ts:
        by[t['task']][t['arm']].append(t[metric])
    tasks = sorted(k for k, v in by.items() if v['G'] and v['B'])
    d = [sum(by[k]['G']) / len(by[k]['G']) - sum(by[k]['B']) / len(by[k]['B']) for k in tasks]
    if not d:
        return None
    rng = random.Random(seed)
    mean = sum(d) / len(d)
    boots = sorted(sum(rng.choice(d) for _ in d) / len(d) for _ in range(10000))
    obs = abs(sum(d))
    nflip = 100000
    hits = sum(abs(sum(x if rng.random() < .5 else -x for x in d)) >= obs - 1e-12 for _ in range(nflip))
    # exact McNemar on rep-matched pairs (same task, same rep)
    pairs = defaultdict(dict)
    for t in ts:
        pairs[(t['task'], t['rep'])][t['arm']] = t[metric]
    b = sum(1 for v in pairs.values() if len(v) == 2 and v['G'] == 1 and v['B'] == 0)
    c = sum(1 for v in pairs.values() if len(v) == 2 and v['G'] == 0 and v['B'] == 1)
    m = b + c
    p_mc = min(1.0, 2 * sum(math.comb(m, i) for i in range(0, min(b, c) + 1)) / 2 ** m) if m else 1.0
    pos, neg = sum(x > 0 for x in d), sum(x < 0 for x in d)
    s = pos + neg
    p_sign = min(1.0, 2 * sum(math.comb(s, i) for i in range(0, min(pos, neg) + 1)) / 2 ** s) if s else 1.0
    return dict(tasks=len(d), mean_diff_G_minus_B=r6(mean), boot_ci95=[r6(boots[249]), r6(boots[9749])],
                signflip_p=r6((hits + 1) / (nflip + 1)), tasks_G_better=pos, tasks_B_better=neg, tasks_tied=len(d) - s,
                sign_test_p=r6(p_sign), mcnemar_pairs_G_only=b, mcnemar_pairs_B_only=c, mcnemar_exact_p=r6(p_mc))


S = dict(n_trials=len(trials), n_workspaces=len(ws_info))
S['by_arm'] = {a: arm_stats([t for t in trials if t['arm'] == a]) for a in ('G', 'B')}
S['primary_accuracy'] = paired(trials)
S['confident_error_paired'] = paired(trials, 'confident_error', seed=1619)
S['abstain_paired'] = paired(trials, 'abstain', seed=1620)
S['runs_paired'] = paired(trials, 'runs', seed=1621)
S['by_trap'] = {str(tr): {a: arm_stats([t for t in trials if t['arm'] == a and t['trap'] == tr]) for a in ('G', 'B')}
                for tr in (True, False)}
S['by_trap_paired'] = {str(tr): paired([t for t in trials if t['trap'] == tr], seed=1622) for tr in (True, False)}
S['by_area'] = {ar: {a: arm_stats([t for t in trials if t['arm'] == a and t['area'] == ar]) for a in ('G', 'B')}
                for ar in sorted(AREA_MODULE)}
S['by_task'] = {tid: {a: ''.join({'correct': 'C', 'wrong': 'W', 'abstain': 'A', 'missing': 'M'}[t['outcome']]
                                 for t in sorted(trials, key=lambda t: t['rep']) if t['task'] == tid and t['arm'] == a)
                      for a in ('G', 'B')} for tid in sorted(BANK)}
G = [t for t in trials if t['arm'] == 'G']
calls = sum(t['engine_calls'] for t in G)
S['genome_use'] = dict(
    trials=len(G), trials_any_engine_call=sum(t['engine_calls'] > 0 for t in G),
    selection_rate_matching_engine=r6(sum(t['matching_engine_used'] for t in G) / len(G)) if G else None,
    engine_calls=calls, engine_call_errors=sum(t['engine_call_errors'] for t in G),
    execution_rate=r6(1 - sum(t['engine_call_errors'] for t in G) / calls) if calls else None,
    calls_with_unknown_keys=sum(t['unknown_key_calls'] for t in G),
    by_area={ar: dict(trials=len(x), used_matching_engine=sum(t['matching_engine_used'] for t in x),
                      accuracy_when_used=r6(sum(t['correct'] for t in x if t['matching_engine_used']) / max(1, sum(t['matching_engine_used'] for t in x))),
                      accuracy_when_not_used=r6(sum(t['correct'] for t in x if not t['matching_engine_used']) / max(1, sum(1 - t['matching_engine_used'] for t in x))))
             for ar in sorted(AREA_MODULE) for x in [[t for t in G if t['area'] == ar]]})
cost = {}
for a in ('G', 'B'):
    ws = [v for v in ws_info.values() if v['arm'] == a]
    tok = [v['subagent_tokens'] for v in ws if v['subagent_tokens'] is not None]
    tu = [v['tool_uses'] for v in ws if v['tool_uses'] is not None]
    k = S['by_arm'][a]['correct']
    cost[a] = dict(workspaces=len(ws), with_usage=len(tok), tokens_total=sum(tok), tokens_mean_per_session=r6(sum(tok) / len(tok)) if tok else None,
                   tokens_per_correct=r6(sum(tok) / k) if tok and k else None, tool_uses_total=sum(tu),
                   tool_uses_per_task=r6(sum(tu) / (6 * len(tu))) if tu else None,
                   lab_actions_total=sum(v['lab_actions'] for v in ws))
pairs_tok = [(ws_info[w]['subagent_tokens'], ws_info[w.replace('G-', 'B-', 1)]['subagent_tokens'])
             for w in ws_info if w.startswith('G-') and w.replace('G-', 'B-', 1) in ws_info
             and ws_info[w]['subagent_tokens'] is not None and ws_info[w.replace('G-', 'B-', 1)]['subagent_tokens'] is not None]
cost['paired_sessions'] = len(pairs_tok)
cost['sessions_G_more_tokens'] = sum(g > b for g, b in pairs_tok)
cost['median_token_ratio_G_over_B'] = r6(sorted(g / b for g, b in pairs_tok)[len(pairs_tok) // 2]) if pairs_tok else None
S['cost'] = cost
S['workspaces'] = ws_info
json.dump(S, open(os.path.join(out, 'summary.json'), 'w'), indent=1, sort_keys=True)
for a in ('G', 'B'):
    s = S['by_arm'][a]
    print(f"{a}: accuracy {s['correct']}/{s['n']} = {s['accuracy']} CI {s['accuracy_ci95']}  wrong {s['wrong']}  abstain {s['abstain']}  "
          f"confident errors {s['confident_errors']}  mean runs {s['mean_runs']}  tokens {cost[a]['tokens_total']}")
print('paired accuracy:', S['primary_accuracy'])
