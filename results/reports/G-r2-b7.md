All six tasks answered. I checked C07, R07, K07 and P07 by running code; Q07 and D07 were worked by hand from the formula and the data.

C07 | 83 | 96 | Union-find over vertices 1..300 using the pairs in edges.txt, counting isolated vertices too. | connectivity.graph raised "Integer endpoints required" when given the edges as a list of int tuples (nodes=301), so I counted the components with my own code.
Q07 | 9/28 | 95 | Erlang-C formula for M/M/2 with a=1.5 and ρ=0.75 gives P0=1/7, Lq=27/14, and Wq=Lq/λ=9/28. | none (I didn't use queue_mm1; it only covers one server)
R07 | 1/3 | 96 | Exact support enumeration with fractions gives p=(1/3,1/2,1/6) and game value 0, and each column's payoff checks to 0. regret_matching gives about (0.334,0.501,0.165), which agrees. | none
K07 | 1 | 96 | Brute force over all 2^10 colourings: 12 have no monochromatic triangle, and they form 1 class under vertex relabelling plus colour swap (the pentagon/pentagram split). | none
P07 | 26467/2 | 95 | Each node sends 1/3 to itself, i+1 and i+7, and each receives 1/3 from three nodes, so the matrix is doubly stochastic; the self-loops and strong connectivity mean every estimate converges to the mean of i², which is 26467/2. | none (a 1000-round simulation reached only about 13350 against the limit of 13233.5, so mixing on this ring is slow)
D07 | NOT_IDENTIFIABLE | 92 | {z} is the smallest valid backdoor set, but the z=high stratum has only treated rows, so the task's rule says the estimate can't be computed. | none (I didn't use causal.estimate)
