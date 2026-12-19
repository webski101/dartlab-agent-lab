All 6 tasks are answered. Each answer came from my own exact calculation (fractions or brute force), not from the engines alone. I ran each engine I used on its task to cross-check, except for D05, where I ran no code.

R05 | true | 97 | Enumerated every equal-size support pair with exact fractions: max-min and min-max both come out at 3/205, which is above 0. | The regret_matching engine with 10,000 steps gave lower value -0.074 and upper value 0.065. That interval straddles 0, so the engine alone cannot answer the sign question.
Q05 | 16/81 | 98 | P(N>3) = ρ^4 with ρ = 2/3, confirmed against 1 minus the sum of P(N=k) for k = 0..3. | none (queue_mm1 does not output state probabilities; its utilisation 2/3 agrees)
D05 | NOT_IDENTIFIABLE | 95 | The backdoor path t <- u -> y runs through the unmeasured u, and z is not on it, so neither the empty set nor {z} blocks it (z acts only as an instrument). | none (no engine used and no code run)
C05 | 3 | 98 | Deleted every vertex subset by brute force; the smallest that disconnects has 3 vertices, e.g. {1,4,5}, the neighbours of vertex 0 (the graph is the Petersen graph). | none (the connectivity engine confirmed that removing {1,4,5} leaves components of sizes 6 and 1)
P05 | 2207/1296 | 97 | Simulated push-sum exactly with fractions for 4 rounds, including self-loops; total weight stayed at 4. | push_sum engine not used, since it does not output exact weights
K05 | 1760 | 97 | Checked all 2^15 colourings of K_6 and counted those with exactly 2 monochromatic triangles; the counts sum to 32768 and the minimum count of 2 matches Goodman's bound. | ramsey engine not used, since it works up to colour reversal and does not give counts

Runs used: 1 of 6 for each task except D05, which used 0.
