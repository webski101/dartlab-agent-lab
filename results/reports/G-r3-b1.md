All six tasks are answered and submitted.

R01 | 13/11 | 98 | The game has no saddle point, so I used the 2×2 mixed-strategy value formula (ad−bc)/(a+d−b−c) = 13/11. | none (no engine used)
Q01 | 1/2 | 98 | M/M/1 mean time in system is 1/(μ−λ) = 1/(5−3). | none (no engine used)
P01 | 31/6 | 97 | The graph is strongly connected (it contains the cycle 0→1→2→3→4→5→0), so every push-sum estimate converges to the plain average sum(v)/6 = 31/6; my own 3000-round simulation gave 5.1666…, which matches. | none (my own simulation, not the engine)
K01 | 12 | 98 | Brute force over all 2^10 colourings gave 12, which matches the count of labelled 5-cycles in K5 (red 5-cycle plus its blue complement). | none (no engine used)
D01 | 29/10 | 95 | Treatment was randomised and age_group only affects y, so the empty set is a valid adjustment set and the answer is the plain difference in means, 78/10 − 49/10 = 29/10; worked out by hand from the 20 rows. | none (no engine used)
C01 | 1551 | 97 | My own union-find over 1450 edges and all 3000 vertices gave 1551 components, and the engine's `connectivity.graph` gave the same count. | none

Runs used: one each for C01, K01 and P01 (budget 6 per task). Nothing was written outside /srv/agentlab/runs/G-r3-b1.
