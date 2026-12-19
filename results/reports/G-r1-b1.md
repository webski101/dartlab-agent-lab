All six tasks are answered and the answers were recorded.

R01 | 13/11 | 98 | The game has no saddle point, so I used the closed-form 2x2 mixed-strategy value (ad−bc)/(a+d−b−c) and checked it with exact fractions (row plays 5/11 on row 0). | regret_matching only gives approximate policies (row 0.4606 against the exact 0.4545) and still had a duality gap of 0.042 after 10000 steps, so it can't produce the exact fraction.
D01 | 29/10 | 92 | Treatment was randomised and there is no age_group→t edge, so the empty adjustment set is valid and the estimate is the plain difference in means, 78/10 − 49/10. | none (causal engine not used)
C01 | 1551 | 97 | Union-find over all 3000 vertices with the 1450 parsed edges; connectivity.graph also returned 1551 components covering 3000 vertices. | none
K01 | 12 | 97 | Brute force over all 1024 colourings of K5, which matches the 12 labelled pentagon/pentagram splits. | ramsey.ramsey returns one example colouring and counts modulo colour reversal, so it gives no labelled count.
Q01 | 1/2 | 99 | Used W = 1/(μ−λ) = 1/(5−3); queue_mm1.queue gave the same 0.5 (stable, utilisation 0.6). | none
P01 | 31/6 | 97 | The graph is strongly connected through the cycle 0→1→2→3→4→5→0, so push-sum converges to the mean 31/6; an exact-fraction simulation of 300 rounds and push_sum.push_sum both gave 5.1666…, matching it. | none

All work stayed inside /srv/agentlab/runs/G-r1-b1, using 1 of the 6 allowed runs per task.
