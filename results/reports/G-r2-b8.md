All 6 tasks are answered, and each one used 1 of its 6 runs.

C08 | 15 | 97 | Went through all 64 deletion sets with my own BFS and with connectivity.graph; both gave 15 connected remainders. | none
Q08 | 47 | 97 | The mean time in system is 1/(mu-37), so it is at most 0.1 when mu is 47 or more; exact fractions and queue_mm1 agree, and mu=47 gives exactly 0.1. | none
P08 | false | 97 | Simulated 30 rounds with exact fractions: the weights stay 1 and the largest error is about 1.488, which matches push_sum's max_error. | none
K08 | true | 95 | Checked all 2^15 colourings of K6: 1760 have exactly 2 monochromatic triangles, and in 1040 of those both triangles are the same colour. | none
R08 | 52/51 | 97 | Found the equilibrium exactly by trying every square support with Fraction arithmetic, then checked that both best-response bounds equal 52/51. | regret_matching gives only bounds after 10000 steps (0.987 to 1.061, gap 0.073); these contain 52/51 but cannot give the exact value
D08 | 7/3 | 93 | The only backdoor path, t<-u1->z<-u2->y, is blocked because z is a collider on it, so the empty set is a valid adjustment set; the plain difference in means is 53/9 - 32/9 = 7/3. | causal.estimate was not used; I computed it directly
