"""Attribute every failed code run (non-zero exit) to its cause, and tally engine errors and
self-reported tool problems. Usage: python3 -I blockers/attribution.py RUNS_DIR REPORTS_DIR OUT_JSON"""
import glob, json, os, re, sys
from collections import Counter

runs_dir, rep_dir, out = sys.argv[1:4]
failed, errors = [], Counter()
for ws in sorted(os.listdir(runs_dir)):
    d = os.path.join(runs_dir, ws)
    calls = [json.loads(l) for l in open(os.path.join(d, 'engine_calls.jsonl'))] if os.path.exists(os.path.join(d, 'engine_calls.jsonl')) else []
    for c in calls:
        if not c['ok']:
            errors[(c['func'], c['error'].split(':')[1].strip() if ':' in c['error'] else c['error'])] += 1
    for r in map(json.loads, open(os.path.join(d, 'log.jsonl'))):
        if r['kind'] != 'run' or r['rc'] == 0:
            continue
        eng = [c for c in calls if c['task'] == r['task'] and c['run'] == r['run'] and not c['ok']]
        last = r['stderr'].strip().splitlines()[-1] if r['stderr'].strip() else ''
        failed.append(dict(ws=ws, task=r['task'], run=r['run'], cause='engine' if eng else 'agent code',
                           engine_error=eng[0]['error'] if eng else None, last_stderr_line=last[:160]))
# self-reported problems (the fifth field of each answer line in the final reports)
PATTERNS = {
    'regret: approximate only / no exact value': r'regret.{0,80}(approx|bracket|bound|gap|converge)',
    'push_sum: underflow on valid graph': r'underflow',
    'push_sum: 128-node cap / misleading message': r'(128|magnitude at most)',
    'connectivity: tuple edges rejected': r'tuple',
    'connectivity: fraction uses original n': r'original',
    'connectivity: undirected only': r'undirected',
    'connectivity: 0-based labels only': r'(0-based|start at 0|starting at 0|dummy)',
    'queue: M/M/1 only': r'(only (does |models |handles |covers )?M/M/1|one server|only M/M/1)',
    'queue: mean_wait_queue naming / no Lq or P(N>k)': r'(mean_wait_queue|state probabilities)',
    'ramsey: no counts / existence only / n<=6': r'ramsey.{0,120}(count|existence|n ?≤ ?6|n <= 6|3.6|witness|counterexample)',
    'engines return floats, not exact values': r'(returns? (a )?floats?|not exact values|floating-point)',
    'causal: needs a full protocol': r'full protocol',
}
lines = []
for f in sorted(glob.glob(os.path.join(rep_dir, '*.md'))):
    arm = os.path.basename(f)[0]
    for l in open(f):
        parts = [p.strip() for p in l.split('|')]
        if len(parts) >= 5 and re.match(r'^[RPKCQD]0\d$', parts[0]):
            lines.append((arm, os.path.basename(f)[:-3], parts[0], parts[-1]))
reported = {k: {'G': 0, 'B': 0} for k in PATTERNS}
for arm, ws, task, prob in lines:
    for k, pat in PATTERNS.items():
        if re.search(pat, prob, re.I):
            reported[k][arm] += 1
res = dict(failed_runs=failed, failed_by_arm_and_cause=Counter(f"{f['ws'][0]}:{f['cause']}" for f in failed),
           engine_errors={f'{a} | {b}': n for (a, b), n in errors.most_common()},
           report_lines=len(lines), report_lines_with_a_problem={a: sum(1 for x in lines if x[0] == a and not x[3].lower().startswith('none')) for a in 'GB'},
           self_reported_problem_mentions=reported)
json.dump(res, open(out, 'w'), indent=1, sort_keys=True, default=str)
print(json.dumps({k: v for k, v in res.items() if k != 'failed_runs'}, indent=1, default=str))
for f in failed:
    print(f)
