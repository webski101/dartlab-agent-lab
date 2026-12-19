All 6 tasks are answered, using 1 of 6 runs on each. For every task I worked out the answer with my own exact code (using fractions) and then checked it against the matching DartLab Genome engine. All six agreed.

Q02 | 49/18 | 97 | I used the M/M/1 formula Lq = ρ²/(1−ρ) with ρ = 7/9 and fraction arithmetic. | The queue engine's `mean_wait_queue` returns Wq = ρ/(μ−λ) = 7/18, which is a time, despite a name that suggests a count; it has no output for Lq, the mean number waiting.
D02 | 1/2 | 95 | I stratified on {z}, the minimal backdoor set, and took the stratum-size-weighted difference in means with exact fractions. | none (`causal.estimate` matched: 0.5 for both the stratified and IPW estimates)
C02 | 1700 | 96 | I removed the 60 listed vertices and ran union-find over the remaining edges. | none (`connectivity.graph` matched)
R02 | -1/7 | 98 | I enumerated supports exactly and checked the equilibrium p=(1/7, 4/35, 26/35), q=(1/7, 3/7, 3/7). | none, but `regret_matching` only gives an approximation (bounds [−0.163, −0.132] after 10000 steps), so I didn't rely on it for the exact value.
K02 | 6 | 99 | This is R(3,3)=6; the `ramsey` engine found triangle-free colourings for n=3–5 and none for n=6. | none (it searches modulo colour reversal, which is fine for this question)
P02 | 981/251 | 96 | I simulated the push-sum exactly with fractions, with self-loops and equal splits for 3 rounds (x₂=109/24, w₂=251/216). | none (`push_sum` returns floats only, but its 3.90836… matches)

Files: /srv/agentlab/runs/G-r2-b2/prompt.txt, /srv/agentlab/runs/G-r2-b2/genome/queue_mm1.py (where the misleading `mean_wait_queue` is).
