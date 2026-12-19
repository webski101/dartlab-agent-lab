Task P06

Synchronous push-sum on a directed graph with nodes 0..3. Node i holds a pair (x_i, w_i), initially (v_i, 1). In every round each node splits its x and its w equally among itself (a self-loop is always present) and each of its distinct out-neighbours; then every node sums what it received. The estimate of node i is x_i / w_i.

Initial values v = [20, 1, 2, 3]
Directed edges (from, to) = [[0, 1], [0, 2], [1, 2], [2, 3], [3, 1]]

As the number of rounds goes to infinity, what value does the estimate of node 0 converge to?

Answer format: Give the exact value as an integer or a reduced fraction p/q (a decimal approximation is scored wrong).
