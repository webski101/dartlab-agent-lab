All 6 tasks are answered.

Q07 | 9/28 | 97 | Used the exact M/M/2 (Erlang C) formula with fractions: P0 = 1/7, Lq = 27/14, Wq = Lq/λ = 9/28. | The library's queue engine only does M/M/1 (one server), so I computed this myself.
P07 | 26467/2 | 95 | Push-sum on a strongly connected graph with self-loops converges to the plain average, here the mean of i² for i = 0..199 = 26467/2; a 3000-round simulation reached 13233.495, still closing in on 13233.5. | Mixing on this ring-like graph is slow, so even 3000 rounds don't fully converge; the push_sum engine's 1000-step cap would be too short. I simulated it by hand instead.
D07 | NOT_IDENTIFIABLE | 93 | z is a confounder, so the smallest valid adjustment set is {z}, but the z=high stratum has only treated rows (4 treated, 0 untreated), so the stratified estimate can't be computed. | The data header is lowercase z; my first `head` output appeared to show "Z", which caused a KeyError in one run.
C07 | 83 | 96 | Ran the connectivity engine on 301 nodes (index 0 as a dummy) and subtracted the dummy's component, then checked with my own union-find on 1..300; both gave 83. | The engine only takes labels starting at 0, so 1-based labels need the dummy-node workaround.
K07 | 1 | 95 | Checked all 1024 colourings of K5: 12 have no monochromatic triangle (the 5-cycle / complementary 5-cycle colourings), and they collapse to 1 class under relabelling and colour swap. | none (I didn't use the ramsey engine; I enumerated directly)
R07 | 1/3 | 96 | Support enumeration with exact fractions gave the unique optimal row strategy (1/3, 1/2, 1/6) with game value 0; regret matching gave about (0.334, 0.501, 0.165). | Regret matching only gives an approximation (duality gap about 0.028 after 10000 steps), not exact fractions.

Runs per task: D07 used 2; every other task used 1.
