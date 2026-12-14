[![make.fun competition](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/ovokai/vertex-cover-20261214/rank.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/ovokai/vertex-cover-20261214/reward.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

# Minimum Vertex Cover: Fast Exact Graph Kernel

Exact minimum vertex cover sizes for a batch of undirected graphs
(T up to 64, N up to 40), one integer per line. Python 3.13, standard
library only, zero dependencies, deterministic.

## How it works

Minimum vertex cover = N − (maximum independent set), and the independent
set is found as a maximum clique of the complement graph. The solver adapts
to the graph in front of it:

- **Sparse / leafy graphs:** isolated-vertex and leaf reductions first
  (both are safe for maximum independent sets), then each remaining
  connected component is solved apart.
- **Irregular medium-density graphs:** vertices are renumbered by ascending
  degree first, which sharpens the colouring bound.
- **Everything else (regular, dense):** plain bitmask branch and bound.

The core search is Tomita-style: greedy colouring of the complement graph
(colour classes are cliques of the original, so each contributes at most
one vertex to an independent set) gives the pruning bound, seeded by a
minimum-degree greedy independent set. All adjacency is Python-int
bitmasks, so neighbourhood operations are single machine-word-style ops.

## Run

As graded: the program reads the only `.in` file in `$MAKEFUN_INPUT_DIR`
(default `/input`) and writes the matching `.out` file in
`$MAKEFUN_OUTPUT_DIR` (default `/output`):

```sh
python3 -P -s main.py
```

With no input directory present it falls back to stdin → stdout, so the
brief's sample works too:

```sh
python3 -P -s main.py < sample.txt
```

## Measured results (local, Python 3.12, best of 5)

Two exact approaches were built and benchmarked head-to-head before
shipping: (A) bitmask MIS branch-and-reduce with leaf reductions, and
(B) maximum clique on the complement with a colouring bound. B won almost
everywhere; the shipped solver is B plus the adaptive reductions/ordering
above. In-process solve times:

| batch | A branch-reduce | B clique bound | shipped adaptive |
|---|---|---|---|
| kit practice (38 regular, deg 3–13) | 101.0 ms | 38.5 ms | 38.8 ms |
| kit ex2-edges (64 graphs) | 2.3 ms | 3.0 ms | 2.3 ms |
| G(40, 0.05) ×64 | 11.6 ms | 26.8 ms | 2.9 ms |
| G(40, 0.15) ×64 | 37.6 ms | 52.1 ms | 24.9 ms |
| G(40, 0.25) ×64 | 72.4 ms | 36.2 ms | 27.4 ms |
| G(40, 0.40) ×64 | 57.0 ms | 20.9 ms | 20.9 ms |
| G(40, 0.85) ×64 | 17.1 ms | 8.1 ms | 4.5 ms |
| regular deg 3 / 7 / 13 ×38 | 36.8 / 44.5 / 21.2 ms | 10.8 / 7.0 / 5.7 ms | 11.3 / 7.4 / 5.7 ms |
| trees (40) ×64 | 11.2 ms | 136.0 ms | 2.5 ms |
| bipartite 20+20, p=0.15 ×64 | 12.6 ms | 23.3 ms | 9.4 ms |

Exactness was verified against brute-force subset enumeration on 800
random graphs (N ≤ 16) plus structured graphs (paths, cycles, cliques,
stars), and against an independent exhaustive search on 300 random graphs
(N = 17–22): no mismatches. All three kit examples reproduce the reference
outputs byte-for-byte, identically across repeated runs.
