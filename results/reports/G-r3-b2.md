All 6 tasks are answered, each using 1 of its 6 runs. In every task my own exact standard-library calculation matched the Genome engine.

P02 | 981/251 | 95 | Ran 3 rounds of push-sum by hand in exact fractions (self-loop plus distinct out-neighbours); the push_sum engine gave the same estimate, 3.90837. | none
K02 | 6 | 98 | Checked every colouring for n=3..6 by brute force: K_5 has a colouring with no monochromatic triangle and K_6 has none, matching ramsey (5 found a counterexample, 6 exhausted all colourings). | none
Q02 | 49/18 | 97 | Used Lq = rho^2/(1-rho) with rho = 7/9 in exact fractions; the engine agrees (lambda × mean_wait_queue = 2.7222). | queue_mm1 calls Wq (time spent waiting) "mean_wait_queue", which is easy to mistake for Lq (number waiting); it also gives no Lq field directly.
R02 | -1/7 | 97 | Enumerated supports in exact fractions and checked optimality for both players (row 1/7, 4/35, 26/35; column 1/7, 3/7, 3/7); regret matching brackets this at [-0.163, -0.132]. | Regret matching is only approximate: after 10,000 steps the duality gap is still 0.031, so it cannot give the exact value by itself.
C02 | 1700 | 96 | Ran union-find on the graph after deleting the 60 removed vertices (1,940 remain); the connectivity engine gives the same component sizes [1700, 6, 5, 4, ...]. | none
D02 | 1/2 | 97 | Stratified on z, the smallest valid backdoor set: each stratum has 25 rows and effects 11/10 and -1/10, averaging to 1/2; causal.estimate gives backdoor 0.5 and IPW 0.5. | none
