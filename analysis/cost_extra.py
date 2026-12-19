"""Exploratory (not pre-registered) cost contrasts between matched sessions.
Usage: python3 -I analysis/cost_extra.py results/agent_usage.jsonl results/runs OUT_JSON"""
import json, math, os, sys

usage_p, runs, out = sys.argv[1:4]
U = {u['ws']: u for u in map(json.loads, open(usage_p))}
FLOOR = 157057  # pilot session: arm B, 2 trivial practice tasks, 0 code runs (excluded from analysis)


def sign_p(k, n):
    m = min(k, n - k)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(m + 1)) / 2 ** n)


def wall(ws):
    return sum(r['wall_s'] for r in map(json.loads, open(os.path.join(runs, ws, 'log.jsonl'))) if r['kind'] == 'run')


rows = []
for ws in sorted(U):
    if ws.startswith('G-'):
        b = ws.replace('G-', 'B-', 1)
        rows.append(dict(pair=ws[2:], tokens=(U[ws]['subagent_tokens'], U[b]['subagent_tokens']), tool_uses=(U[ws]['tool_uses'], U[b]['tool_uses']),
                         duration_ms=(U[ws]['duration_ms'], U[b]['duration_ms']), code_wall_s=(round(wall(ws), 3), round(wall(b), 3))))
res = {}
for k in ('tokens', 'tool_uses', 'duration_ms', 'code_wall_s'):
    g = [r[k][0] for r in rows]
    b = [r[k][1] for r in rows]
    more = sum(x > y for x, y in zip(g, b))
    less = sum(x < y for x, y in zip(g, b))
    res[k] = dict(G_mean=round(sum(g) / len(g), 3), B_mean=round(sum(b) / len(b), 3), mean_diff=round((sum(g) - sum(b)) / len(g), 3),
                  pairs_G_more=more, pairs_G_less=less, ties=len(g) - more - less, sign_test_p=sign_p(more, more + less))
g = [r['tokens'][0] - FLOOR for r in rows]
b = [r['tokens'][1] - FLOOR for r in rows]
res['tokens_above_pilot_floor'] = dict(floor=FLOOR, G_mean=round(sum(g) / len(g), 1), B_mean=round(sum(b) / len(b), 1),
                                       ratio=round(sum(g) / sum(b), 3),
                                       note='floor = tokens of a near-empty pilot session; approximates fixed per-session overhead')
res['pairs'] = rows
json.dump(res, open(out, 'w'), indent=1, sort_keys=True)
for k, v in res.items():
    if k != 'pairs':
        print(k, v)
