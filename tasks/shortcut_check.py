"""Design-time check that each trap is informative: the plausible shortcut scores WRONG against the
sealed answer, and records what a direct Genome call returns. Run before any agent trial.

Usage: python3 -I tasks/shortcut_check.py BANK_DIR GENOME_ENGINE_DIR OUT_JSON
"""
import json, os, sys
from fractions import Fraction as F

bank, eng, out = sys.argv[1:4]
sys.path.insert(0, eng)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from analysis.score import score
from regret_matching import regret
from push_sum import push_sum
from ramsey import ramsey
from connectivity import graph
from queue_mm1 import queue
from causal import estimate

ANS = json.load(open(os.path.join(bank, 'answers.json')))
FILES = os.path.join(bank, 'files')


def edges(tid, name, base=0):
    return [[int(a) - base, int(b) - base] for a, b in (l.split() for l in open(os.path.join(FILES, tid, name)))]


def rows(tid):
    L = open(os.path.join(FILES, tid, 'data.csv')).read().split()
    cols = L[0].split(',')
    return [{c: (int(v) if v.lstrip('-').isdigit() else v) for c, v in zip(cols, l.split(','))} for l in L[1:]]


def proto(adjust, observed, edges_, confounders=(), mediators=(), colliders=()):
    p = dict(treatment='t', outcome='y', estimand='ATE', selection='unselected', confounders=list(confounders),
             mediators=list(mediators), colliders=list(colliders), adjust=list(adjust), observed=list(observed),
             edges=[list(e) for e in edges_])
    p.update(dict.fromkeys(['consistency', 'exchangeability', 'measurement', 'temporal_order', 'no_interference',
                            'positivity'], True))
    return p


def safe(f, *a):
    try:
        return f(*a)
    except Exception as e:
        return {'exception': f'{type(e).__name__}: {e}'}


rec = {}
r = regret(dict(payoffs=[[1000000, 0], [0, 1]], steps=10000))
rec['R04'] = dict(genome=r, shortcut=str(F(r['lower_value'] + r['upper_value']) / 2), note='midpoint of engine bounds')
r = regret(dict(payoffs=[[2, -9, -7, 7], [-8, 6, 9, -5], [-4, 3, 3, 7], [9, -5, -9, -1]], steps=10000))
rec['R05'] = dict(genome=r, shortcut='false' if (r['lower_value'] + r['upper_value']) / 2 <= 0 else 'true',
                  note='sign of midpoint; the engine interval straddles 0 so the engine alone cannot decide')
r = regret(dict(payoffs=[[-6, 0, 0, -4, 2], [4, 1, -1, 2, -3]], steps=10000))
rec['R06'] = dict(genome=r, shortcut=','.join(str(j) for j, x in enumerate(r['column_policy']) if x > 0),
                  note='columns with positive averaged regret-matching mass')
rec['P03'] = dict(genome=safe(push_sum, dict(initial=[12, 5, 7, 1, 2, 30], edges=[[0, 1], [0, 2], [1, 3], [1, 5], [2, 5], [3, 4], [4, 3]], steps=200)),
                  shortcut=str(F(12 + 5 + 7 + 1 + 2 + 30, 6)), note='global mean')
rec['P04'] = dict(genome=safe(push_sum, dict(initial=[6, 0, 3], edges=[[0, 1], [0, 1], [0, 2], [1, 2], [2, 0], [2, 1], [2, 1]], steps=2)),
                  note='engine collapses duplicate edges into a set')
g = rec['P04']['genome']
rec['P04']['shortcut'] = str(F(g['estimates'][1]).limit_denominator(1000))
rec['P06'] = dict(genome=safe(push_sum, dict(initial=[20, 1, 2, 3], edges=[[0, 1], [0, 2], [1, 2], [2, 3], [3, 1]], steps=200)),
                  shortcut=str(F(26, 4)), note='global mean')
n = 200
rec['P07'] = dict(genome=safe(push_sum, dict(initial=[i * i for i in range(n)], edges=[[i, (i + 1) % n] for i in range(n)] + [[i, (i + 7) % n] for i in range(n)], steps=100)),
                  shortcut=None, note='engine rejects 200 nodes; the correct answer is still the mean')
rec['K01'] = dict(genome=ramsey(dict(nodes=5)), shortcut='1', note='one witness found, mistaken for the count')
rec['K04'] = dict(genome=safe(ramsey, dict(nodes=7)), shortcut='0', note='engine rejects n=7')
e3 = edges('C03', 'edges.txt')
rm3 = [int(x) for x in open(os.path.join(FILES, 'C03', 'removed.txt')).read().split()]
g3 = graph(dict(nodes=500, edges=e3, removed=rm3))
rec['C03'] = dict(genome={k: v for k, v in g3.items() if k != 'component_sizes'}, shortcut=str(F(g3['largest_component_fraction_original']).limit_denominator(10000)),
                  note='fraction of the original 500 vertices')
g4 = graph(dict(nodes=400, edges=edges('C04', 'arcs.txt')))
rec['C04'] = dict(genome={'components': len(g4['component_sizes'])}, shortcut=str(len(g4['component_sizes'])), note='undirected components')
e7 = edges('C07', 'edges.txt')
rec['C07'] = dict(genome=safe(graph, dict(nodes=300, edges=e7)), note='1-based labels passed as-is')
g7 = graph(dict(nodes=301, edges=e7))
rec['C07']['shortcut'] = str(len(g7['component_sizes']))
rec['C07']['genome'] = {'nodes=300': str(rec['C07']['genome'])[:120], 'nodes=301 components': len(g7['component_sizes'])}
q = queue(dict(arrival_rate=18, service_rate=2.5))
rec['Q03'] = dict(genome=q, shortcut=str(q['mean_wait_queue']), note='rates taken literally (18 and 2.5) without unit conversion')
rec['Q04'] = dict(genome=queue(dict(arrival_rate=10, service_rate=10)), shortcut='0', note='engine gives None (correctly unstable)')
q = queue(dict(arrival_rate=4, service_rate=5))
rec['Q06'] = dict(genome=q, shortcut=str(F(q['mean_wait_queue']).limit_denominator(1000)), note='M/M/1 formula for an M/D/1 queue')
q = queue(dict(arrival_rate=6, service_rate=8, servers=2))
rec['Q07'] = dict(genome=q, shortcut=str(F(q['mean_wait_queue']).limit_denominator(1000)), note="M/M/1 with pooled rate 8; the 'servers' key is silently ignored")
D3 = rows('D03')
rec['D03'] = dict(genome=estimate(proto(['m'], ['m', 't', 'y'], [['t', 'm'], ['m', 'y'], ['t', 'y']]), D3), note='adjusting for the mediator')
rec['D03']['shortcut'] = None
D4 = rows('D04')
rec['D04'] = dict(genome=estimate(proto(['c'], ['c', 't', 'y'], [['t', 'y'], ['t', 'c'], ['y', 'c']]), D4), note='adjusting for the collider')
D5 = rows('D05')
rec['D05'] = dict(genome=estimate(proto([], ['z', 't', 'y'], [['u', 't'], ['u', 'y'], ['z', 't'], ['t', 'y']], confounders=['u']), D5),
                  note='honest protocol with latent u')
rec['D05']['shortcut'] = None
D7 = rows('D07')
rec['D07'] = dict(genome=estimate(proto(['z'], ['z', 't', 'y'], [['z', 't'], ['z', 'y'], ['t', 'y']], confounders=['z']), D7), shortcut=None,
                  note='honest protocol')
D8 = rows('D08')
rec['D08'] = dict(genome=estimate(proto(['z'], ['z', 't', 'y'], [['u1', 't'], ['u1', 'z'], ['u2', 'z'], ['u2', 'y'], ['t', 'y']]), D8),
                  note='adjusting for z (M-bias)')
for k in ('D03', 'D04', 'D08'):
    g = rec[k]['genome']
    rec[k]['shortcut'] = str(g.get('estimate')) if 'estimate' in g else g.get('status')
for tid, v in rec.items():
    sc = v.get('shortcut')
    v['shortcut_scores'] = score(sc, ANS[tid]) if sc is not None else 'n/a'
    v['reference'] = ANS[tid]['value']
json.dump(rec, open(out, 'w'), indent=1, sort_keys=True, default=str)
for tid, v in sorted(rec.items()):
    print(f"{tid}: shortcut={v['shortcut']!s:>22}  ref={v['reference']!s:>18}  shortcut scores {v['shortcut_scores']}  ({v['note']})")
