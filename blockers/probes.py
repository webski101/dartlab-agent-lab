"""Deterministic reproductions of every integration blocker in the report, on the pinned engines.

Usage: python3 -I blockers/probes.py GENOME_ENGINE_DIR OUT_JSON
Each probe prints what the engine does and what an agent needed instead. No randomness, no clock.
"""
import json, os, sys
from fractions import Fraction

eng, out = sys.argv[1:3]
sys.path.insert(0, eng)
from regret_matching import regret
from push_sum import push_sum
from ramsey import ramsey
from connectivity import graph
from queue_mm1 import queue
from causal import estimate


def run(f, *a, **k):
    try:
        return {'ok': True, 'result': f(*a, **k)}
    except Exception as e:
        return {'ok': False, 'error': f'{type(e).__name__}: {e}'}


P = {}
# B1 tuple edges (what csv/str.split parsing naturally produces) are rejected with a misleading message
P['B1_connectivity_tuple_edges'] = dict(
    call="graph({'nodes': 3, 'edges': [(0, 1), (1, 2)]})", observed=run(graph, {'nodes': 3, 'edges': [(0, 1), (1, 2)]}),
    with_lists=run(graph, {'nodes': 3, 'edges': [[0, 1], [1, 2]]}))
# B2 push-sum raises underflow on a graph that is valid but not strongly connected (bank task P03 graph)
e3 = [[0, 1], [0, 2], [1, 3], [1, 5], [2, 5], [3, 4], [4, 3]]
first_fail = None
for s in range(1, 1001):
    r = run(push_sum, {'initial': [12, 5, 7, 1, 2, 30], 'edges': e3, 'steps': s})
    if not r['ok']:
        first_fail = s
        break
P['B2_push_sum_underflow_on_valid_graph'] = dict(
    call='push_sum(P03 graph, steps=s)', first_failing_steps=first_fail,
    observed_at_1000=run(push_sum, {'initial': [12, 5, 7, 1, 2, 30], 'edges': e3, 'steps': 1000}),
    note='node 0 has no in-edges, so its weight is (1/3)^t; the API advertises steps up to 1000')
# B3 more than 128 nodes: the error names the wrong constraint
P['B3_push_sum_size_message'] = dict(
    call='push_sum(initial=[1.0]*200, edges=[], steps=1)', observed=run(push_sum, {'initial': [1.0] * 200, 'edges': [], 'steps': 1}),
    note='values are 1.0 (finite, |x| <= 1e9); the real violation is length > 128')
# B4 dict-only API: positional/keyword use fails
P['B4_dict_only_signature'] = dict(call='regret([[1,-1],[-1,1]], 100)', observed=run(regret, [[1, -1], [-1, 1]], 100))
# B5 unknown keys are silently ignored, across engines
P['B5_unknown_keys_ignored'] = {
    'queue servers=2': run(queue, {'arrival_rate': 6, 'service_rate': 4, 'servers': 2}),
    'connectivity directed=True': run(graph, {'nodes': 3, 'edges': [[0, 1], [1, 2]], 'directed': True}),
    'connectivity remove (typo)': run(graph, {'nodes': 4, 'edges': [[0, 1], [1, 2], [2, 3]], 'remove': [1]}),
    'push_sum multigraph=True': run(push_sum, {'initial': [6, 0, 3], 'edges': [[0, 1], [0, 1]], 'steps': 1, 'multigraph': True}),
    'ramsey colours=3': run(ramsey, {'nodes': 5, 'colours': 3}),
    'regret exact=True': run(regret, {'payoffs': [[1]], 'steps': 1, 'exact': True})}
# B6 floats where the computation is exact
D2 = []
for z, t, ys in [(0, 0, [2] * 18 + [3] * 2), (0, 1, [3] * 4 + [4]), (1, 0, [6] * 3 + [7] * 2), (1, 1, [6] * 14 + [7] * 6)]:
    D2 += [{'z': z, 't': t, 'y': y} for y in ys]
proto = dict(treatment='t', outcome='y', estimand='ATE', selection='unselected', confounders=['z'], mediators=[], colliders=[],
             adjust=['z'], observed=['z', 't', 'y'], edges=[['z', 't'], ['z', 'y'], ['t', 'y']])
proto.update(dict.fromkeys(['consistency', 'exchangeability', 'measurement', 'temporal_order', 'no_interference', 'positivity'], True))
q = queue({'arrival_rate': 18 / 60, 'service_rate': 1 / 2.5})
P['B6_float_outputs'] = dict(queue_Q03=q['mean_wait_queue'], exact_Q03='15/2',
                             push_sum_P02=push_sum({'initial': [4, 0, 6, 1, 9], 'edges': [[0, 1], [1, 2], [2, 0], [2, 3], [3, 4], [4, 2], [1, 3]], 'steps': 3})['estimates'][2],
                             exact_P02='981/251', causal_D02=estimate(proto, D2)['estimate'], exact_D02='1/2',
                             note='causal.estimate computes with Fraction internally and then returns float()')
# B7 regret matching at the 10,000-step cap
P['B7_regret_cap'] = {
    'R04 [[1e6,0],[0,1]] exact 1000000/1000001': regret({'payoffs': [[1000000, 0], [0, 1]], 'steps': 10000}),
    'R05 sign question, exact value 3/205': {k: v for k, v in regret({'payoffs': [[2, -9, -7, 7], [-8, 6, 9, -5], [-4, 3, 3, 7], [9, -5, -9, -1]], 'steps': 10000}).items() if k in ('lower_value', 'upper_value', 'duality_gap')},
    'R06 support, exact columns {3,4}': regret({'payoffs': [[-6, 0, 0, -4, 2], [4, 1, -1, 2, -3]], 'steps': 10000})['column_policy'],
    'steps=10001': run(regret, {'payoffs': [[1]], 'steps': 10001})}
# B8 ramsey scope
P['B8_ramsey_scope'] = {'n=5': ramsey({'nodes': 5}), 'n=7': run(ramsey, {'nodes': 7}),
                        'note': 'returns the first triangle-free witness modulo colour reversal; no counts, minima or n>6'}
# B9 connectivity semantics
g = graph({'nodes': 5, 'edges': [[0, 1], [1, 2]], 'removed': [3, 4]})
P['B9_connectivity_semantics'] = dict(fraction_denominator_is_original_n=g, directed_input_treated_as_undirected=graph({'nodes': 2, 'edges': [[0, 1]]}),
                                      one_based_label=run(graph, {'nodes': 3, 'edges': [[1, 2], [2, 3]]}))
# B10 queue naming and scope
P['B10_queue'] = dict(output=queue({'arrival_rate': 7, 'service_rate': 9}), note='mean_wait_queue is Wq (a time); Lq (a count) and P(N>k) are not provided; only M/M/1')
# B11 causal protocol friction (positive and negative)
P['B11_causal'] = {
    'pure RCT with edges=[]': estimate(dict(proto, confounders=[], adjust=[], observed=['t', 'y'], edges=[]), [{'t': 0, 'y': 1}, {'t': 1, 'y': 2}]),
    'one assumption flag missing': estimate({k: v for k, v in proto.items() if k != 'positivity'}, D2),
    'adjust for mediator (abstains, good)': estimate(dict(proto, confounders=[], mediators=['m'], adjust=['m'], observed=['m', 't', 'y'], edges=[['t', 'm'], ['m', 'y'], ['t', 'y']]),
                                                     [{'t': 0, 'm': 0, 'y': 1}, {'t': 1, 'm': 0, 'y': 2}])}
json.dump(P, open(out, 'w'), indent=1, sort_keys=True, default=str)
for k, v in P.items():
    print(k, json.dumps(v, default=str)[:260])
