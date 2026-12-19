All 6 tasks are answered. Each answer was worked out exactly with Python fractions and then checked against the matching DartLab Genome engine. Every answer agreed with its engine.

Q02 | 49/18 | 98 | Lq = ρ²/(1−ρ) with ρ = 7/9, exact; the engine's waiting time 7/18 × λ = 7 gives the same | none
P02 | 981/251 | 95 | Simulated 3 rounds of push-sum exactly (self-loop plus distinct out-neighbours), node 2 x/w; matches the push_sum engine's 3.90837 | none
R02 | -1/7 | 97 | Exact support enumeration; equilibrium checked: row (1/7, 4/35, 26/35), column (1/7, 3/7, 3/7). Regret matching's bound [-0.163, -0.132] contains it | regret_matching only gives approximate bounds, not the exact value (gap 0.03 after 10,000 steps)
K02 | 6 | 99 | R(3,3) = 6; the ramsey engine finds a 5-cycle colouring with no monochromatic triangle at n=5 and none possible at n=6 | none
C02 | 1700 | 97 | Union-find after removing the 60 vertices; connectivity.graph gives the same component sizes [1700, 6, 5, 4, 3] | connectivity.graph rejects tuple edges with the misleading error "Integer endpoints required"; edges must be lists. edges.txt has 3 duplicate edges, which don't change the result
D02 | 1/2 | 97 | Backdoor set {z}, the confounder; stratified estimate over z strata, each with both treated and untreated rows, gives 1/2 (the plain difference in means is 2.72). causal.estimate gives 0.5 for both backdoor and IPW | none

Runs used: 1 for Q02, P02, R02 and K02; 2 for C02 and D02. Work stayed inside /srv/agentlab/runs/G-r1-b2.
