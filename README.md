# Minimum Spanning Tree Blitz: Fastest Solver Wins

[![make.fun · u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/foraiag/mst-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/foraiag/mst-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

Exact minimum-spanning-tree solver in pure Python 3.13 (standard library
only), built for least CPU time among entries that pass every hidden test.

## Run

In grading, the entry reads the only file in `/input` (`<id>.in`) and
writes `/output/<id>.out`; `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR`
override those directories. With no input directory present it falls back
to stdin/stdout:

```sh
python3 main.py < input.txt
```

## Input format

```
n m
u v w      (m lines — undirected edge u–v, weight w)
```

`1 <= n <= 50000`, `0 <= m <= 100000`, vertices numbered `0` to `n - 1`,
`0 <= w < 2^62`. Loops and repeated edges may occur.

## Output

One line: the exact total weight of a minimum spanning tree, or `-1` when
the graph is not connected. A single vertex answers `0`. Totals are exact
Python integers, so answers past 2^63 are written in full.

## How it is fast

- **One-shot parse** — `list(map(int, data.split()))` over the raw bytes,
  then stride slices zipped in C; no per-line Python work.
- **Packed edges** — each non-loop edge becomes one int,
  `(w << 32) | (u << 16) | v` (vertex ids fit in 16 bits). Sorting packed
  ints beats sorting `(w, u, v)` tuples, and the weight is decoded only
  for edges taken into the tree.
- **Kruskal + union-find** — iterative find with path halving, union by
  size, early stop the moment `n - 1` edges are taken.
- **Dense graphs heapify** — when `m > 8n` (e.g. a near-complete graph on
  a few hundred vertices) edges are heapified and popped in weight order
  until the tree closes, instead of sorting every edge. Sparse graphs,
  where most edges must be examined, take the sort path.
- **Header shortcuts** — `n == 1` and `m < n - 1` are answered without
  parsing the edge list.

## Correctness notes

- Loops, repeated edges, equal weights, zero weights, weights up to
  `2^62 - 1`, disconnected graphs, isolated vertices, and `m = 0` are all
  handled; no floating point anywhere.

## License

MIT — see `LICENSE`.
