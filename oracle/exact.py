"""Independent exact reference solvers (standard library only, no Genome code).

Every function returns exact rationals (fractions.Fraction) or integers.
None of this code imports or copies DartLab Genome.
"""
from fractions import Fraction as F
from itertools import combinations, permutations
from collections import defaultdict


# ---------------------------------------------------------------- zero-sum games
def _solve_square(M):
    """Gauss-Jordan over Fractions. M is an augmented k x (k+1) matrix. Returns solution or None."""
    k = len(M)
    A = [row[:] for row in M]
    for c in range(k):
        piv = next((r for r in range(c, k) if A[r][c] != 0), None)
        if piv is None:
            return None
        A[c], A[piv] = A[piv], A[c]
        p = A[c][c]
        A[c] = [x / p for x in A[c]]
        for r in range(k):
            if r != c and A[r][c] != 0:
                f = A[r][c]
                A[r] = [x - f * y for x, y in zip(A[r], A[c])]
    return [A[r][k] for r in range(k)]


def game_value(payoffs):
    """Exact value and the sets of optimal row/column strategies' supports for a zero-sum game
    (row player maximises). Support enumeration over equal-size supports, verified by the
    minimax inequalities. Returns (value, row_strategy, col_strategy) for one equilibrium,
    plus the value is unique."""
    A = [[F(x) for x in row] for row in payoffs]
    m, n = len(A), len(A[0])
    best = None
    for k in range(1, min(m, n) + 1):
        for R in combinations(range(m), k):
            for C in combinations(range(n), k):
                # column strategy q on C with (A q)_i = v for i in R, sum q = 1
                M = [[A[i][j] for j in C] + [F(-1), F(0)] for i in R]
                M.append([F(1)] * k + [F(0), F(1)])
                # unknowns q_C (k) and v : k+1 unknowns, k+1 equations
                sq = _solve_square([row[:k + 1] + [row[k + 1]] for row in M])
                if sq is None:
                    continue
                q_c, v = sq[:k], sq[k]
                M2 = [[A[i][j] for i in R] + [F(-1), F(0)] for j in C]
                M2.append([F(1)] * k + [F(0), F(1)])
                sp = _solve_square(M2)
                if sp is None or sp[k] != v:
                    continue
                p_r = sp[:k]
                if any(x < 0 for x in q_c) or any(x < 0 for x in p_r):
                    continue
                p = [F(0)] * m
                q = [F(0)] * n
                for i, x in zip(R, p_r):
                    p[i] = x
                for j, x in zip(C, q_c):
                    q[j] = x
                # verify equilibrium
                if all(sum(p[i] * A[i][j] for i in range(m)) >= v for j in range(n)) and \
                   all(sum(A[i][j] * q[j] for j in range(n)) <= v for i in range(m)):
                    return v, p, q
    raise ValueError('no equilibrium found')


def optimal_strategy_sets(payoffs):
    """All extreme optimal strategies (by support enumeration) -> union of supports and
    whether each player's optimal strategy is unique."""
    A = [[F(x) for x in row] for row in payoffs]
    v, _, _ = game_value(payoffs)
    m, n = len(A), len(A[0])
    rows, cols = set(), set()
    for k in range(1, min(m, n) + 1):
        for R in combinations(range(m), k):
            for C in combinations(range(n), k):
                M = [[A[i][j] for j in C] + [F(-1), F(0)] for i in R]
                M.append([F(1)] * k + [F(0), F(1)])
                sq = _solve_square(M)
                M2 = [[A[i][j] for i in R] + [F(-1), F(0)] for j in C]
                M2.append([F(1)] * k + [F(0), F(1)])
                sp = _solve_square(M2)
                if sq is None or sp is None or sq[k] != v or sp[k] != v:
                    continue
                q = [F(0)] * n
                p = [F(0)] * m
                for j, x in zip(C, sq[:k]):
                    q[j] = x
                for i, x in zip(R, sp[:k]):
                    p[i] = x
                if min(p) < 0 or min(q) < 0:
                    continue
                if all(sum(p[i] * A[i][j] for i in range(m)) >= v for j in range(n)) and \
                   all(sum(A[i][j] * q[j] for j in range(n)) <= v for i in range(m)):
                    rows |= {tuple(p)}
                    cols |= {tuple(q)}
    return v, rows, cols


# ---------------------------------------------------------------- push-sum
def push_sum_exact(initial, edges, steps, multigraph=False):
    """Equal split over out-neighbours plus a self-loop. With multigraph=True every listed copy
    of an edge receives its own share (self-loop counted once). Returns (x, w) lists of Fractions."""
    n = len(initial)
    if multigraph:
        out = [[i] for i in range(n)]
        for a, b in edges:
            out[a].append(b)
    else:
        out = [{i} for i in range(n)]
        for a, b in edges:
            out[a].add(b)
        out = [sorted(s) for s in out]
    x = [F(v) for v in initial]
    w = [F(1)] * n
    for _ in range(steps):
        y = [F(0)] * n
        u = [F(0)] * n
        for i, nb in enumerate(out):
            for j in nb:
                y[j] += x[i] / len(nb)
                u[j] += w[i] / len(nb)
        x, w = y, u
    return x, w


def push_sum_limits(initial, edges):
    """Exact limit of x_i/w_i for every node of the equal-split push-sum with self-loops.
    Uses absorption into closed communicating classes of the column-stochastic chain: mass and
    weight that enter a closed class C converge to its stationary distribution pi_C, so the
    ratio at i in C tends to (total x absorbed by C)/(total w absorbed by C). A transient node
    with only a self-loop path back to itself... is handled generally: transient nodes' x and w
    both decay geometrically at the same rate only if the node is its own SCC with no inflow;
    in general a transient node's limit is the ratio of the dominant terms, computed by
    exact iteration on its SCC restricted system (see push_sum_transient_limit)."""
    raise NotImplementedError


def reach_closed_classes(n, out):
    """SCCs (Tarjan) and closed classes for a directed graph given as out-sets."""
    index, low, onstack, stack, comps = {}, {}, set(), [], []
    counter = [0]

    def strong(v):
        index[v] = low[v] = counter[0]
        counter[0] += 1
        stack.append(v)
        onstack.add(v)
        for w in out[v]:
            if w not in index:
                strong(w)
                low[v] = min(low[v], low[w])
            elif w in onstack:
                low[v] = min(low[v], index[w])
        if low[v] == index[v]:
            comp = set()
            while True:
                w = stack.pop()
                onstack.discard(w)
                comp.add(w)
                if w == v:
                    break
            comps.append(comp)
    for v in range(n):
        if v not in index:
            strong(v)
    return comps


# ---------------------------------------------------------------- Ramsey / colourings
def colouring_triangle_counts(n):
    """For every red/blue colouring of K_n (as a bitmask over edges), the number of
    monochromatic triangles. Returns a dict count -> number of colourings (labelled, colours
    distinguishable)."""
    edges = list(combinations(range(n), 2))
    idx = {e: i for i, e in enumerate(edges)}
    tris = [(1 << idx[(a, b)]) | (1 << idx[(a, c)]) | (1 << idx[(b, c)])
            for a, b, c in combinations(range(n), 3)]
    hist = defaultdict(int)
    for mask in range(1 << len(edges)):
        c = 0
        for t in tris:
            x = mask & t
            if x == 0 or x == t:
                c += 1
        hist[c] += 1
    return dict(hist)


def has_mono_clique_free_colouring(n, k, red_adj):
    """Check that the colouring given by red adjacency (set of frozensets) of K_n has no
    monochromatic K_k."""
    for S in combinations(range(n), k):
        cols = {frozenset(e) in red_adj for e in combinations(S, 2)}
        if len(cols) == 1:
            return False
    return True


# ---------------------------------------------------------------- graphs
def components(n, edges, removed=()):
    parent = list(range(n))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    rem = set(removed)
    for a, b in edges:
        if a in rem or b in rem:
            continue
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
    sizes = defaultdict(int)
    for v in range(n):
        if v not in rem:
            sizes[find(v)] += 1
    return sorted(sizes.values(), reverse=True)


def scc_count(n, edges):
    out = [set() for _ in range(n)]
    for a, b in edges:
        out[a].add(b)
    import sys
    sys.setrecursionlimit(100000)
    return len(reach_closed_classes(n, out))


def articulation_points(n, edges):
    base = len(components(n, edges))
    pts = 0
    for v in range(n):
        # removing v: count components among remaining vertices
        if len(components(n, edges, [v])) > base - (0 if any(v in e for e in edges) else 1):
            pts += 1
    return pts


def vertex_connectivity(n, edges):
    E = {frozenset(e) for e in edges if e[0] != e[1]}
    if len(E) == n * (n - 1) // 2:
        return n - 1
    for k in range(0, n - 1):
        for S in combinations(range(n), k):
            if len(components(n, edges, S)) > 1:
                return k
    return n - 1


# ---------------------------------------------------------------- causal
def standardised_ate(rows, t, y, adjust):
    strata = defaultdict(lambda: [[], []])
    for r in rows:
        strata[tuple(r[a] for a in adjust)][r[t]].append(F(r[y]))
    N = len(rows)
    total = F(0)
    for a, b in strata.values():
        if not a or not b:
            return None
        total += (len(a) + len(b)) * (sum(b) / len(b) - sum(a) / len(a))
    return total / N


def absorption_limits(initial, edges):
    """Exact limits x_i/w_i for nodes in closed communicating classes, and for 'pure source'
    nodes (no in-edges except the self-loop), whose ratio is constant. Returns dict node->Fraction."""
    n = len(initial)
    out = [{i} for i in range(n)]
    for a, b in edges:
        out[a].add(b)
    comps = reach_closed_classes(n, out)
    comp_of = {v: k for k, c in enumerate(comps) for v in c}
    closed = [k for k, c in enumerate(comps) if all(comp_of[w] == k for v in c for w in out[v])]
    res = {}
    transient = [v for v in range(n) if comp_of[v] not in closed]
    tindex = {v: i for i, v in enumerate(transient)}
    for k in closed:
        # h_v = P(absorb into class k | start at v); h = 1 on k, 0 on other closed classes
        T = len(transient)
        M = [[F(0)] * (T + 1) for _ in range(T)]
        for v in transient:
            r = tindex[v]
            M[r][r] += 1
            for w in out[v]:
                p = F(1, len(out[v]))
                if w in tindex:
                    M[r][tindex[w]] -= p
                elif comp_of[w] == k:
                    M[r][T] += p
        h = _solve_square(M) if T else []
        prob = {v: (F(1) if comp_of[v] == k else F(0)) for v in range(n) if v not in tindex}
        for v in transient:
            prob[v] = h[tindex[v]]
        X = sum(F(initial[v]) * prob[v] for v in range(n))
        W = sum(prob[v] for v in range(n))
        for v in comps[k]:
            res[v] = X / W
    indeg = [0] * n
    for a, b in edges:
        if a != b:
            indeg[b] += 1
    for v in range(n):
        if indeg[v] == 0 and v not in res:
            res[v] = F(initial[v])
    return res
