"""Pre-registered power calculation (Monte Carlo, seeded, stdlib only).

Model: 48 tasks; per-task baseline accuracy p_t drawn from a pessimistic-to-optimistic mixture
(27 'ordinary' tasks with p=0.92, 21 trap tasks with p=0.55, matching the bank's trap count);
Genome changes every task's accuracy by delta (clipped to [0,1]); 3 runs per arm per task.
Test: two-sided sign-flip permutation test on the 48 per-task mean differences (as pre-registered),
approximated here by 400 random flips per simulated study for speed. Prints power by delta.
"""
import random

rng = random.Random(20261219)
T, REPS, SIMS, FLIPS = 48, 3, 600, 400
base = [0.92] * 27 + [0.55] * 21


def study(delta):
    d = []
    for p in base:
        q = min(1, max(0, p + delta))
        g = sum(rng.random() < q for _ in range(REPS)) / REPS
        b = sum(rng.random() < p for _ in range(REPS)) / REPS
        d.append(g - b)
    obs = abs(sum(d))
    hits = sum(abs(sum(x if rng.random() < .5 else -x for x in d)) >= obs - 1e-12 for _ in range(FLIPS))
    return (hits + 1) / (FLIPS + 1) < 0.05


for delta in (0.0, 0.05, 0.10, 0.15, 0.20, -0.10, -0.15):
    pw = sum(study(delta) for _ in range(SIMS)) / SIMS
    print(f'delta={delta:+.2f}  rejection rate={pw:.3f}')
