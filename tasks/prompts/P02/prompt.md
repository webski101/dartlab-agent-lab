Task P02

Synchronous push-sum on a directed graph with nodes 0..4. Node i holds a pair (x_i, w_i), initially (v_i, 1). In every round each node splits its x and its w equally among itself (a self-loop is always present) and each of its distinct out-neighbours; then every node sums what it received. The estimate of node i is x_i / w_i.

Initial values v = [4, 0, 6, 1, 9]
Directed edges (from, to) = [[0, 1], [1, 2], [2, 0], [2, 3], [3, 4], [4, 2], [1, 3]]

What is the estimate of node 2 after exactly 3 rounds?

Answer format: Give the exact value as an integer or a reduced fraction p/q (a decimal approximation is scored wrong).
