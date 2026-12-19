#!/bin/sh
# Fetch the exact engines under test into ./_engine (third-party code, kept apart from the harness),
# and copy AGENTS.md (present only on main) next to them, as the Genome-arm agents saw it.
set -e
git clone -q https://github.com/ivxxbeats/DartLab-Genome.git _engine
cd _engine
git show aa6a4663501201d5e420a000e9fd673ce16e1a27:AGENTS.md > ../_AGENTS.md
git checkout -q v0.1.0-preview
test "$(git rev-parse HEAD)" = 31a25e2038fe7c1e89965b9f1e69ca21f9af3a29
cd engines/six-engine-preview
sha256sum -c - <<'SUMS'
9b524cadaf796bfb3c9f306426b9f63a6dfa6e8636b0c7a256b33c2088290465  regret_matching.py
1db48f98867196b4a06b88eddbe13304253e36007993b9267b3d4257e3f9b3f0  push_sum.py
36b28a056340738cce63f95f434a0d00bb076e596a3280bda3552eb6581cc488  ramsey.py
3d5ed7aa6b630c657829f6d65555d081b695b74b577cfe8e554ccf0bd48e93ef  connectivity.py
256990b922d652127838d79b98d0bab56ea82835dc93fdc53d0cd5650232e0fc  queue_mm1.py
d854169ed8d7c5bbf63a3ed2dfdba8340973c77857abf65518656fdf8e415197  causal.py
SUMS
