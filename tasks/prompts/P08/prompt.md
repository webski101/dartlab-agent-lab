Task P08

Synchronous push-sum on a directed graph with nodes 0..7. Node i holds a pair (x_i, w_i), initially (v_i, 1). In every round each node splits its x and its w equally among itself (a self-loop is always present) and each of its distinct out-neighbours; then every node sums what it received. The estimate of node i is x_i / w_i.

Initial values v = [0, 0, 0, 0, 0, 0, 0, 64]
Directed edges (from, to) = [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [5, 6], [6, 7], [7, 0]]

After exactly 30 rounds, is the largest absolute difference between any node's estimate and the average of the initial values strictly less than 0.01?

Answer format: Answer true or false.
