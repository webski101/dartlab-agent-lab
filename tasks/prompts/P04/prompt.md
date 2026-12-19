Task P04

Push-sum variant on a directed multigraph with nodes 0..2. Node i holds a pair (x_i, w_i), initially (v_i, 1). In every round each node splits its x and its w into equal shares: one share for itself (a single self-loop) plus one share for EVERY listed copy of each outgoing edge, so an edge listed twice carries two shares. Then every node sums what it received. The estimate of node i is x_i / w_i.

Initial values v = [6, 0, 3]
Directed edges (from, to), duplicates intentional = [[0, 1], [0, 1], [0, 2], [1, 2], [2, 0], [2, 1], [2, 1]]

What is the estimate of node 1 after exactly 2 rounds?

Answer format: Give the exact value as an integer or a reduced fraction p/q (a decimal approximation is scored wrong).
