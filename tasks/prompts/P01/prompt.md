Task P01

Synchronous push-sum on a directed graph with nodes 0..5. Node i holds a pair (x_i, w_i), initially (v_i, 1). In every round each node splits its x and its w equally among itself (a self-loop is always present) and each of its distinct out-neighbours; then every node sums what it received. The estimate of node i is x_i / w_i.

Initial values v = [3, 7, 1, 8, 2, 10]
Directed edges (from, to) = [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [5, 0], [0, 3], [4, 1]]

As the number of rounds goes to infinity, what value does the estimate of node 5 converge to?

Answer format: Give the exact value as an integer or a reduced fraction p/q (a decimal approximation is scored wrong).
