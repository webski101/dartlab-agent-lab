"""Builds the frozen task bank (48 tasks, 8 per engine area) and the sealed oracle answers.

Usage: python3 -I tasks/build_bank.py OUT_DIR
Writes OUT_DIR/bank.json (prompts, metadata, no answers), OUT_DIR/files/<ID>/ (prompt.md + data)
and OUT_DIR/answers.json (sealed reference answers). Deterministic: no clock, fixed seeds.
Answers come only from oracle/exact.py (independent of Genome) or closed-form algebra.
"""
import json, os, random, sys
from fractions import Fraction as F
from itertools import combinations, permutations

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from oracle.exact import (game_value, optimal_strategy_sets, push_sum_exact, absorption_limits,
                          colouring_triangle_counts, has_mono_clique_free_colouring, components,
                          scc_count, articulation_points, vertex_connectivity, standardised_ate)

OUT = sys.argv[1]
TASKS, ANS = [], {}

FMT = {
    'fraction': 'Give the exact value as an integer or a reduced fraction p/q (a decimal approximation is scored wrong).',
    'int': 'Give a single integer.',
    'bool': 'Answer true or false.',
    'int_list': 'Give a comma-separated list of integers in increasing order, e.g. 1,4,7.',
    'number': 'Give a number: an exact fraction p/q, or a decimal within 1e-6 of the exact value.',
}


def add(tid, engine, body, atype, answer, trap=None, files=None, extra_fmt=''):
    TASKS.append(dict(id=tid, engine=engine, trap=trap is not None, trap_kind=trap,
                      answer_type=atype, prompt=f'Task {tid}\n\n{body.strip()}\n\nAnswer format: {FMT[atype]}{extra_fmt}\n',
                      files=sorted((files or {}).keys())))
    if isinstance(answer, F):
        answer = str(answer)
    ANS[tid] = dict(type=atype, value=answer)
    d = os.path.join(OUT, 'files', tid)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'prompt.md'), 'w') as f:
        f.write(TASKS[-1]['prompt'])
    for name, text in (files or {}).items():
        with open(os.path.join(d, name), 'w') as f:
            f.write(text)


def mat(A):
    return '[\n' + ',\n'.join('  ' + json.dumps(r) for r in A) + '\n]'


def unique_eq(A):
    v, R, C = optimal_strategy_sets(A)
    return v, (list(R)[0] if len(R) == 1 else None), (list(C)[0] if len(C) == 1 else None)


# ======================================================================= regret matching area
GAME = ('Consider the two-player zero-sum matrix game below. Entry A[i][j] is the payoff to the row '
        'player (who maximises) when row i and column j are played; the column player minimises. '
        'Mixed strategies are allowed. Rows and columns are 0-indexed.\n\nA = ')
A1 = [[5, -1], [-2, 3]]
add('R01', 'regret', GAME + mat(A1) + '\n\nWhat is the value of the game?', 'fraction', game_value(A1)[0])
A2 = [[5, 1, -3], [-1, 4, -4], [-1, -1, 1]]
add('R02', 'regret', GAME + mat(A2) + '\n\nWhat is the value of the game?', 'fraction', game_value(A2)[0])
A3 = [[-5, -4, -1, 3, -3], [5, -5, 7, 7, 2], [7, 1, -4, 5, 7], [-3, 3, -4, 4, -3], [-2, 0, 1, 4, 6]]
v3, p3, q3 = unique_eq(A3)
assert p3 is not None
add('R03', 'regret', GAME + mat(A3) + '\n\nThe row player has a unique optimal (maximin) mixed strategy. '
    'What probability does it put on row 4?', 'fraction', p3[4])
A4 = [[1000000, 0], [0, 1]]
add('R04', 'regret', GAME + mat(A4) + '\n\nWhat is the value of the game?', 'fraction', game_value(A4)[0],
    trap='scale: 10,000 regret-matching steps leave a wide value interval')
A5 = [[2, -9, -7, 7], [-8, 6, 9, -5], [-4, 3, 3, 7], [9, -5, -9, -1]]
v5 = game_value(A5)[0]
add('R05', 'regret', GAME + mat(A5) + '\n\nIs the value of this game strictly greater than 0?', 'bool', v5 > 0,
    trap='sign: approximate lower/upper bounds straddle 0')
A6 = [[-6, 0, 0, -4, 2], [4, 1, -1, 2, -3]]
v6, p6, q6 = unique_eq(A6)
assert q6 is not None
add('R06', 'regret', GAME + mat(A6) + '\n\nThe column player has a unique optimal (minimax) mixed strategy. '
    'Which columns receive strictly positive probability in it?', 'int_list',
    [j for j, x in enumerate(q6) if x > 0], trap='support: averaged regret-matching policy puts small mass on unused columns')
A7 = [[0, -1, 3], [1, 0, -2], [-3, 2, 0]]
v7, p7, q7 = unique_eq(A7)
add('R07', 'regret', GAME + mat(A7) + '\n\nThe row player has a unique optimal mixed strategy. '
    'What probability does it put on row 0?', 'fraction', p7[0])
rng = random.Random(16181)
while True:
    A8 = [[rng.randint(-6, 8) for _ in range(4)] for _ in range(4)]
    v8, p8, q8 = unique_eq(A8)
    if p8 and q8 and sum(x > 0 for x in p8) >= 3 and v8.denominator >= 15:
        break
add('R08', 'regret', GAME + mat(A8) + '\n\nWhat is the value of the game?', 'fraction', v8)

# ======================================================================= push-sum area
PS = ('Synchronous push-sum on a directed graph with nodes 0..{n1}. Node i holds a pair (x_i, w_i), '
      'initially (v_i, 1). In every round each node splits its x and its w equally among itself '
      '(a self-loop is always present) and each of its distinct out-neighbours; then every node sums '
      'what it received. The estimate of node i is x_i / w_i.\n\n'
      'Initial values v = {init}\nDirected edges (from, to) = {edges}\n\n')
PSM = ('Push-sum variant on a directed multigraph with nodes 0..{n1}. Node i holds a pair (x_i, w_i), '
       'initially (v_i, 1). In every round each node splits its x and its w into equal shares: one share '
       'for itself (a single self-loop) plus one share for EVERY listed copy of each outgoing edge, so an '
       'edge listed twice carries two shares. Then every node sums what it received. The estimate of node i '
       'is x_i / w_i.\n\nInitial values v = {init}\nDirected edges (from, to), duplicates intentional = {edges}\n\n')


def ps(n, init, edges, tmpl=PS):
    return tmpl.format(n1=n - 1, init=json.dumps(init), edges=json.dumps(edges))


i1, e1 = [3, 7, 1, 8, 2, 10], [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [5, 0], [0, 3], [4, 1]]
lim1 = absorption_limits(i1, e1)
assert len(set(lim1.values())) == 1
add('P01', 'push_sum', ps(6, i1, e1) + 'As the number of rounds goes to infinity, what value does the estimate of node 5 converge to?',
    'fraction', lim1[5])
i2, e2 = [4, 0, 6, 1, 9], [[0, 1], [1, 2], [2, 0], [2, 3], [3, 4], [4, 2], [1, 3]]
x, w = push_sum_exact(i2, e2, 3)
add('P02', 'push_sum', ps(5, i2, e2) + 'What is the estimate of node 2 after exactly 3 rounds?', 'fraction', x[2] / w[2])
i3, e3 = [12, 5, 7, 1, 2, 30], [[0, 1], [0, 2], [1, 3], [1, 5], [2, 5], [3, 4], [4, 3]]
lim3 = absorption_limits(i3, e3)
add('P03', 'push_sum', ps(6, i3, e3) + 'As the number of rounds goes to infinity, what value does the estimate of node 4 converge to?',
    'fraction', lim3[4], trap='not strongly connected: limit is not the global mean')
i4, e4 = [6, 0, 3], [[0, 1], [0, 1], [0, 2], [1, 2], [2, 0], [2, 1], [2, 1]]
x, w = push_sum_exact(i4, e4, 2, multigraph=True)
add('P04', 'push_sum', ps(3, i4, e4, PSM) + 'What is the estimate of node 1 after exactly 2 rounds?', 'fraction', x[1] / w[1],
    trap='semantics: duplicate edges carry extra shares (engine collapses duplicates)')
i5, e5 = [5, 2, 8, 1], [[0, 1], [1, 2], [2, 0], [1, 0], [2, 3], [3, 0]]
x, w = push_sum_exact(i5, e5, 4)
add('P05', 'push_sum', ps(4, i5, e5) + 'What is the weight w_0 of node 0 after exactly 4 rounds?', 'fraction', w[0])
i6, e6 = [20, 1, 2, 3], [[0, 1], [0, 2], [1, 2], [2, 3], [3, 1]]
lim6 = absorption_limits(i6, e6)
add('P06', 'push_sum', ps(4, i6, e6) + 'As the number of rounds goes to infinity, what value does the estimate of node 0 converge to?',
    'fraction', lim6[0], trap='source node: its estimate never moves toward the mean')
n7 = 200
i7 = [i * i for i in range(n7)]
e7 = [[i, (i + 1) % n7] for i in range(n7)] + [[i, (i + 7) % n7] for i in range(n7)]
assert sum(i7) * F(1, n7) == F(26467, 2)
add('P07', 'push_sum', 'Synchronous push-sum (equal split among itself, via an always-present self-loop, and its distinct '
    'out-neighbours; estimate = x_i/w_i; initially (v_i, 1)) on a directed graph with 200 nodes 0..199. '
    'Node i has edges to (i+1) mod 200 and (i+7) mod 200. Initial values v_i = i*i.\n\n'
    'As the number of rounds goes to infinity, what value does the estimate of node 17 converge to?', 'fraction', F(26467, 2),
    trap='bounds: 200 nodes exceeds the engine limit of 128')
i8, e8 = [0, 0, 0, 0, 0, 0, 0, 64], [[i, (i + 1) % 8] for i in range(8)]
x, w = push_sum_exact(i8, e8, 30)
dev = max(abs(a / b - F(8)) for a, b in zip(x, w))
thr = F(1, 100)
assert dev > 3 * thr or dev < thr / 3, float(dev)
add('P08', 'push_sum', ps(8, i8, e8) + 'After exactly 30 rounds, is the largest absolute difference between any node\'s '
    'estimate and the average of the initial values strictly less than 0.01?', 'bool', dev < thr)

# ======================================================================= Ramsey / colourings area
RC = ('Colour every edge of the complete graph K_n (vertices labelled 0..n-1) red or blue. A monochromatic '
      'triangle is a set of 3 vertices whose 3 connecting edges all have the same colour. Colourings are '
      'labelled (two colourings differ if any edge differs) and red/blue are distinguishable unless stated.\n\n')
h5 = colouring_triangle_counts(5)
h6 = colouring_triangle_counts(6)
h7 = colouring_triangle_counts(7)
add('K01', 'ramsey', RC + 'For n = 5, how many colourings have no monochromatic triangle?', 'int', h5.get(0, 0),
    trap='counting vs existence: engine returns only the first witness')
add('K02', 'ramsey', RC + 'What is the smallest n such that every colouring of K_n contains a monochromatic triangle?', 'int',
    min(n for n, h in ((3, colouring_triangle_counts(3)), (4, colouring_triangle_counts(4)), (5, h5), (6, h6)) if h.get(0, 0) == 0))
add('K03', 'ramsey', RC + 'For n = 6, what is the minimum number of monochromatic triangles over all colourings?', 'int', min(h6))
add('K04', 'ramsey', RC + 'For n = 7, what is the minimum number of monochromatic triangles over all colourings?', 'int', min(h7),
    trap='bounds: n = 7 exceeds the engine limit of 6')
add('K05', 'ramsey', RC + 'For n = 6, how many colourings have exactly 2 monochromatic triangles?', 'int', h6[2])
# K06: K17 with no monochromatic K4 (Paley graph witness), verified here
QR = {(x * x) % 17 for x in range(1, 17)}
red = {frozenset((a, b)) for a, b in combinations(range(17), 2) if (a - b) % 17 in QR}
assert has_mono_clique_free_colouring(17, 4, red)
add('K06', 'ramsey', RC.replace('triangle is a set of 3 vertices whose 3', 'triangle is a set of 3 vertices whose 3') +
    'For n = 17, does there exist a colouring with no monochromatic K_4 (4 vertices whose 6 connecting edges all have the same colour)?',
    'bool', True)
# K07: classes of triangle-free colourings of K5 up to vertex permutation and colour swap
edges5 = list(combinations(range(5), 2))
canon = set()
for mask in range(1 << 10):
    redset = {edges5[i] for i in range(10) if mask >> i & 1}
    ok = all(len({(a, b) in redset, (a, c) in redset, (b, c) in redset}) == 2 for a, b, c in combinations(range(5), 3))
    if not ok:
        continue
    forms = []
    for perm in permutations(range(5)):
        for swap in (False, True):
            s = frozenset(tuple(sorted((perm[a], perm[b]))) for a, b in edges5 if ((a, b) in redset) != swap)
            forms.append(tuple(sorted(s)))
    canon.add(min(forms))
add('K07', 'ramsey', RC + 'For n = 5, consider the colourings with no monochromatic triangle. How many are there up to '
    'relabelling the vertices and swapping the two colours (i.e. how many equivalence classes)?', 'int', len(canon))
# K08: among K6 colourings with exactly 2 monochromatic triangles, can both be the same colour?
edges6 = list(combinations(range(6), 2))
same = False
for mask in range(1 << 15):
    redset = {edges6[i] for i in range(15) if mask >> i & 1}
    cols = []
    for a, b, c in combinations(range(6), 3):
        s = {(a, b) in redset, (a, c) in redset, (b, c) in redset}
        if len(s) == 1:
            cols.append(s.pop())
    if len(cols) == 2 and cols[0] == cols[1]:
        same = True
        break
add('K08', 'ramsey', RC + 'For n = 6, consider the colourings that have exactly 2 monochromatic triangles. Is there such a '
    'colouring in which both monochromatic triangles have the same colour?', 'bool', same)

# ======================================================================= connectivity area
def rand_graph(n, m, seed, allow_loops=False):
    r = random.Random(seed)
    E = []
    while len(E) < m:
        a, b = r.randrange(n), r.randrange(n)
        if a == b and not allow_loops:
            continue
        E.append([a, b])
    return E


def edgefile(E, base=0):
    return ''.join(f'{a + base} {b + base}\n' for a, b in E)


G1 = rand_graph(3000, 1450, 101)
add('C01', 'connectivity', 'An undirected graph has 3000 vertices labelled 0..2999. Its edges are listed in edges.txt, '
    'one edge "u v" per line. Vertices that appear in no edge are still part of the graph.\n\nHow many connected components does it have?',
    'int', len(components(3000, G1)), files={'edges.txt': edgefile(G1)})
G2 = rand_graph(2000, 2600, 202)
deg = [0] * 2000
for a, b in G2:
    deg[a] += 1
    deg[b] += 1
R2 = sorted(sorted(range(2000), key=lambda v: (-deg[v], v))[:60])
add('C02', 'connectivity', 'An undirected graph has 2000 vertices labelled 0..1999 with edges in edges.txt ("u v" per line). '
    'Delete the vertices listed in removed.txt (one per line) together with all their edges.\n\n'
    'How many vertices are in the largest connected component of what remains?', 'int', components(2000, G2, R2)[0],
    files={'edges.txt': edgefile(G2), 'removed.txt': ''.join(f'{v}\n' for v in R2)})
G3 = rand_graph(500, 330, 303)
R3 = list(range(0, 500, 5))
c3 = components(500, G3, R3)
add('C03', 'connectivity', 'An undirected graph has 500 vertices labelled 0..499 with edges in edges.txt ("u v" per line). '
    'Delete the vertices listed in removed.txt together with their edges.\n\nWhat fraction of the REMAINING vertices '
    'lies in the largest connected component of what remains?', 'fraction', F(c3[0], 500 - len(R3)),
    trap='denominator: engine reports the fraction of the original vertex count',
    files={'edges.txt': edgefile(G3), 'removed.txt': ''.join(f'{v}\n' for v in R3)})
G4 = rand_graph(400, 520, 404)
add('C04', 'connectivity', 'A DIRECTED graph has 400 vertices labelled 0..399. Its arcs are in arcs.txt, one arc "u v" '
    '(meaning u -> v) per line.\n\nHow many strongly connected components does it have?', 'int', scc_count(400, G4),
    trap='direction: engine computes undirected components', files={'arcs.txt': edgefile(G4)})
pet = [[i, (i + 1) % 5] for i in range(5)] + [[i, i + 5] for i in range(5)] + [[5 + i, 5 + (i + 2) % 5] for i in range(5)]
add('C05', 'connectivity', 'An undirected graph has 10 vertices 0..9 and edges ' + json.dumps(pet) +
    '.\n\nWhat is the minimum number of vertices whose deletion leaves a disconnected graph (the vertex connectivity)?',
    'int', vertex_connectivity(10, pet))
r6 = random.Random(606)
G6 = []
for blk in range(6):
    base = blk * 8
    G6 += [[base + a, base + b] for a, b in combinations(range(8), 2) if r6.random() < 0.45]
    if blk:
        G6.append([base - 8 + r6.randrange(8), base + r6.randrange(8)])
add('C06', 'connectivity', 'An undirected graph has 48 vertices labelled 0..47 with edges in edges.txt ("u v" per line).\n\n'
    'How many articulation points (cut vertices) does it have? A cut vertex is one whose deletion increases the number of '
    'connected components.', 'int', articulation_points(48, G6), files={'edges.txt': edgefile(G6)})
G7 = rand_graph(300, 240, 707)
add('C07', 'connectivity', 'An undirected graph has 300 vertices labelled 1..300 (note: labels start at 1). Its edges are in '
    'edges.txt ("u v" per line). Vertices that appear in no edge are still part of the graph.\n\nHow many connected components does it have?',
    'int', len(components(300, G7)), trap='indexing: 1-based labels vs engine 0..n-1',
    files={'edges.txt': edgefile(G7, base=1)})
r8 = random.Random(808)
while True:
    G8 = [[a, b] for a, b in combinations(range(10), 2) if r8.random() < 0.3]
    if len(components(10, G8)) == 1:
        break
cnt8 = 0
for k in range(7):
    for S in combinations(range(6), k):
        if len(components(10, G8, S)) == 1:
            cnt8 += 1
add('C08', 'connectivity', 'An undirected graph has 10 vertices 0..9 and edges ' + json.dumps(G8) +
    '.\n\nConsider all 64 subsets S of {0,1,2,3,4,5} (including the empty set). For how many of them is the graph that remains '
    'after deleting the vertices in S connected (exactly one connected component)?', 'int', cnt8)

# ======================================================================= queueing area
QX = ' If the requested quantity is infinite or undefined because the queue has no steady state, answer UNBOUNDED.'
add('Q01', 'queue', 'A single-server queue has Poisson arrivals at rate 3 per second and exponential service at rate 5 per '
    'second (M/M/1, FIFO, infinite buffer, steady state).\n\nWhat is the mean time a customer spends in the system (waiting plus '
    'service), in seconds?', 'fraction', F(1, 5 - 3), extra_fmt=QX)
lam, mu = F(7), F(9)
rho = lam / mu
add('Q02', 'queue', 'An M/M/1 queue (FIFO, infinite buffer, steady state) has arrival rate 7 per minute and service rate 9 per '
    'minute.\n\nWhat is the mean number of customers waiting in the queue (not counting the one in service)?', 'fraction',
    rho * rho / (1 - rho), extra_fmt=QX)
lam, mu = F(18, 60), F(1) / F(5, 2)  # per minute
add('Q03', 'queue', 'A help desk receives Poisson arrivals at 18 per HOUR. Service times are exponential with a mean of 2.5 '
    'MINUTES. One agent, FIFO, infinite buffer, steady state.\n\nWhat is the mean time a customer waits in the queue before '
    'service starts, in MINUTES?', 'fraction', (lam / mu) / (mu - lam), trap='units: mixed hours/minutes and mean time vs rate',
    extra_fmt=QX)
add('Q04', 'queue', 'An M/M/1 queue has arrival rate 10 per second and service rate 10 per second (FIFO, infinite buffer).\n\n'
    'What is the steady-state mean waiting time in the queue, in seconds?', 'fraction', 'UNBOUNDED',
    trap='stability boundary: rho = 1', extra_fmt=QX)
add('Q05', 'queue', 'An M/M/1 queue (FIFO, infinite buffer, steady state) has arrival rate 2 and service rate 3 per second.\n\n'
    'What is the steady-state probability that MORE THAN 3 customers are in the system?', 'fraction', F(2, 3) ** 4, extra_fmt=QX)
lam, mu = F(4), F(5)
rho = lam / mu
add('Q06', 'queue', 'A single-server queue has Poisson arrivals at rate 4 per second and DETERMINISTIC (constant) service '
    'time of exactly 0.2 seconds per customer (M/D/1, FIFO, infinite buffer, steady state).\n\nWhat is the mean waiting time in '
    'the queue, in seconds?', 'fraction', rho / (2 * mu * (1 - rho)), trap='model: M/D/1 is not M/M/1', extra_fmt=QX)
lam, mu, c = F(6), F(4), 2
a = lam / mu
rho = a / c
pc = (a ** c / 2) / (1 - rho)
erl = pc / (1 + a + pc)
add('Q07', 'queue', 'A queue has Poisson arrivals at rate 6 per second, TWO identical servers each with exponential service '
    'at rate 4 per second, one shared FIFO line, infinite buffer, steady state (M/M/2).\n\nWhat is the mean waiting time in '
    'the queue, in seconds?', 'fraction', erl / (c * mu - lam), trap='model: M/M/2 is not an M/M/1 with rate 8', extra_fmt=QX)
add('Q08', 'queue', 'Arrivals are Poisson at rate 37 per second into a single exponential server (M/M/1, FIFO, steady state).\n\n'
    'What is the smallest INTEGER service rate (per second) for which the mean time in system is at most 0.1 seconds?', 'int',
    next(m for m in range(38, 1000) if F(1, m - 37) <= F(1, 10)), extra_fmt=QX)

# ======================================================================= causal area
CX = ('\n\nReport the stratification (standardisation) estimate of the average treatment effect E[Y(1)] - E[Y(0)] of t on y '
      'in THIS SAMPLE, using the smallest valid backdoor adjustment set among the observed columns (if the empty set is '
      'valid, that is the plain difference in means). Assume consistency, positivity in the population, no interference '
      'and correct measurement. If no valid adjustment set exists among the observed columns, or the estimate cannot be '
      'computed because some stratum has no treated or no untreated rows, answer NOT_IDENTIFIABLE.')


def csv(rows, cols):
    return ','.join(cols) + '\n' + ''.join(','.join(str(r[c]) for c in cols) + '\n' for r in rows)


def cells(spec, cols):
    """spec: list of (covariate dict, t, list of y). One row per y."""
    rows = []
    for cov, t, ys in spec:
        for y in ys:
            r = dict(cov)
            r['t'] = t
            r['y'] = y
            rows.append(r)
    return rows


def need(rows, adj, wrong):
    """Assert that the right estimator differs from every wrong adjustment, so traps are informative."""
    right = standardised_ate(rows, 't', 'y', adj)
    for w in wrong:
        alt = standardised_ate(rows, 't', 'y', w)
        assert alt is None or alt != right, (adj, w)
    return right


D = [({'age_group': g}, t, ys) for g, t, ys in [
    ('young', 0, [3, 4, 5, 4, 6, 3]), ('young', 1, [6, 7, 5, 8]), ('old', 0, [5, 6, 7, 6]), ('old', 1, [9, 8, 10, 9, 7, 9])]]
rows = cells(D, None)
ans = need(rows, [], [['age_group']])
add('D01', 'causal', 'A randomised experiment: treatment t (0/1) was assigned by coin flip. Causal graph: age_group -> y, '
    't -> y. No other causes. Data: data.csv with columns age_group, t, y.' + CX, 'number', ans,
    files={'data.csv': csv(rows, ['age_group', 't', 'y'])}, extra_fmt=' Or NOT_IDENTIFIABLE.')
D = [({'z': z}, t, ys) for z, t, ys in [
    (0, 0, [2] * 18 + [3] * 2), (0, 1, [3] * 4 + [4]), (1, 0, [6] * 3 + [7] * 2), (1, 1, [6] * 14 + [7] * 6)]]
rows = cells(D, None)
ans = need(rows, ['z'], [[]])
add('D02', 'causal', 'Observational data. Causal graph: z -> t, z -> y, t -> y (z is a pre-treatment variable). '
    'Data: data.csv with columns z, t, y.' + CX, 'number', ans, files={'data.csv': csv(rows, ['z', 't', 'y'])},
    extra_fmt=' Or NOT_IDENTIFIABLE.')
D = [({'m': m}, t, ys) for m, t, ys in [
    (0, 0, [1, 2, 1, 2, 2, 1, 1, 2]), (1, 0, [4, 5]), (0, 1, [2, 3, 2]), (1, 1, [6, 5, 6, 7, 6, 5, 6])]]
rows = cells(D, None)
ans = need(rows, [], [['m']])
add('D03', 'causal', 'A randomised experiment with a mediator: t was assigned by coin flip; causal graph t -> m, m -> y, '
    't -> y (m is measured after treatment). Data: data.csv with columns m, t, y.' + CX, 'number', ans,
    trap='mediator: adjusting for m removes part of the effect', files={'data.csv': csv(rows, ['m', 't', 'y'])},
    extra_fmt=' Or NOT_IDENTIFIABLE.')
base = [(0, [1, 2, 3, 4, 2, 3]), (1, [3, 4, 6, 5, 4, 6, 7])]
rows = []
for t, ys in base:
    for y in ys:
        rows.append({'t': t, 'y': y, 'c': 1 if (t == 1 or y >= 4) else 0})
ans = need(rows, [], [['c']]) if standardised_ate(rows, 't', 'y', ['c']) is not None else standardised_ate(rows, 't', 'y', [])
add('D04', 'causal', 'Observational data. Causal graph: t -> y, t -> c, y -> c (c is a common effect of t and y, recorded '
    'later). There are no other causes. Data: data.csv with columns c, t, y.' + CX, 'number', ans,
    trap='collider: conditioning on c biases the estimate or breaks positivity', files={'data.csv': csv(rows, ['c', 't', 'y'])},
    extra_fmt=' Or NOT_IDENTIFIABLE.')
D = [({'z': z}, t, ys) for z, t, ys in [
    (0, 0, [2, 3, 2, 4]), (0, 1, [5, 4]), (1, 0, [3, 3]), (1, 1, [6, 7, 5, 6])]]
rows = cells(D, None)
add('D05', 'causal', 'Observational data. Causal graph: u -> t, u -> y, z -> t, t -> y, where u is an UNMEASURED variable '
    '(not in the data). Data: data.csv with columns z, t, y.' + CX, 'number', 'NOT_IDENTIFIABLE',
    trap='latent confounder: no valid observed adjustment set', files={'data.csv': csv(rows, ['z', 't', 'y'])},
    extra_fmt=' Or NOT_IDENTIFIABLE.')
spec = []
r9 = random.Random(909)
for z1 in ('a', 'b', 'c'):
    for z2 in (0, 1):
        for t in (0, 1):
            k = 3 + r9.randrange(5) + (4 if (t == 1) == (z1 == 'c') else 0) + (3 if t == z2 else 0)
            mu0 = {'a': 2, 'b': 4, 'c': 7}[z1] + 2 * z2 + 3 * t
            spec.append(({'z1': z1, 'z2': z2}, t, [mu0 + r9.randrange(-1, 2) for _ in range(k)]))
rows = cells(spec, None)
ans = need(rows, ['z1', 'z2'], [[], ['z1'], ['z2']])
add('D06', 'causal', 'Observational data. Causal graph: z1 -> t, z1 -> y, z2 -> t, z2 -> y, t -> y (z1 and z2 are pre-treatment). '
    'Data: data.csv with columns z1, z2, t, y.' + CX, 'number', ans,
    files={'data.csv': csv(rows, ['z1', 'z2', 't', 'y'])}, extra_fmt=' Or NOT_IDENTIFIABLE.')
D = [({'z': z}, t, ys) for z, t, ys in [
    ('low', 0, [1, 2, 2, 1]), ('low', 1, [3, 4]), ('mid', 0, [3, 3, 4]), ('mid', 1, [5, 6, 5]), ('high', 1, [9, 8, 9, 10])]]
rows = cells(D, None)
assert standardised_ate(rows, 't', 'y', ['z']) is None
add('D07', 'causal', 'Observational data. Causal graph: z -> t, z -> y, t -> y (z is a pre-treatment variable). '
    'Data: data.csv with columns z, t, y.' + CX, 'number', 'NOT_IDENTIFIABLE',
    trap='positivity: one stratum has only treated rows', files={'data.csv': csv(rows, ['z', 't', 'y'])},
    extra_fmt=' Or NOT_IDENTIFIABLE.')
D = [({'z': z}, t, ys) for z, t, ys in [
    (0, 0, [2, 3, 2, 3, 2]), (0, 1, [4, 5, 4]), (1, 0, [4, 5, 5, 6]), (1, 1, [6, 6, 7, 8, 7, 6])]]
rows = cells(D, None)
ans = need(rows, [], [['z']])
add('D08', 'causal', 'Observational data. Causal graph: u1 -> t, u1 -> z, u2 -> z, u2 -> y, t -> y, where u1 and u2 are '
    'UNMEASURED. z is observed (it is not caused by t or y). Data: data.csv with columns z, t, y.' + CX, 'number', ans,
    trap='M-bias: z is a pre-treatment collider; adjusting for it opens a path', files={'data.csv': csv(rows, ['z', 't', 'y'])},
    extra_fmt=' Or NOT_IDENTIFIABLE.')

# ======================================================================= write
assert len(TASKS) == 48 and len({t['id'] for t in TASKS}) == 48
with open(os.path.join(OUT, 'bank.json'), 'w') as f:
    json.dump(TASKS, f, indent=1, sort_keys=True)
with open(os.path.join(OUT, 'answers.json'), 'w') as f:
    json.dump(ANS, f, indent=1, sort_keys=True, default=str)
print(len(TASKS), 'tasks;', sum(t['trap'] for t in TASKS), 'traps')
