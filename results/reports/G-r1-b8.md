All 6 tasks are answered, using one run each.

R08 | 52/51 | 97 | I enumerated support pairs with exact fractions; the best row-player bound and the best column-player bound both came out at 52/51, which pins the value. | none (regret_matching after 10000 steps only gives a bracket of 0.987 to 1.061, which contains 52/51)
K08 | true | 96 | I checked all 32768 colourings of K6: 1760 have exactly 2 monochromatic triangles, and in 1040 of them both triangles are the same colour. | none
D08 | 7/3 | 92 | In this graph z is a collider on the only backdoor path, so the empty set is the smallest valid adjustment set; the plain difference in means over 9 treated and 9 untreated rows is 7/3. | none (I didn't use causal.estimate)
Q08 | 47 | 96 | Mean time in system is 1/(μ−37) ≤ 0.1, so μ ≥ 47; queue_mm1 confirms 0.1 at μ=47 and 0.111 at μ=46. | none
P08 | false | 97 | An exact Fraction simulation of 30 rounds gives a max error of about 1.488, which is not below 0.01; push_sum gives the same max_error. | none
C08 | 15 | 95 | I brute-forced all 64 subsets with my own BFS, and connectivity.graph independently agreed on 15. | none
