# Futoshiki Blitz: Fastest Inequality Grid Solver

[![make.fun](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/c/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989) [![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/Auuuaa/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989-entry/rank.svg)](https://make.fun/c/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989) [![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/Auuuaa/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989-entry/reward.svg)](https://make.fun/c/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

A fast Futoshiki solver in pure Python (stdlib only). Each puzzle is an
N x N grid (4 <= N <= 8) to fill with 1..N once per row and column,
respecting inequality constraints `grid[r1][c1] < grid[r2][c2]`, with a
unique solution. Input is a batch: first line `T`, then per puzzle
`N K`, N grid lines (0 = empty), and K inequality lines. Output is the
solved grids, N space-separated lines per puzzle, consecutive.

## Algorithm

- **Bitmask domains**: each cell's candidates are one small int
  (bit `v-1` set means value `v` is still possible), so copying the
  whole search state for a branch is a single cheap list copy.
- **Constraint propagation to a fixpoint** before any branching:
  - singleton elimination across every row and column (with duplicate
    detection),
  - inequality bound pruning (`a < b` forces `a < max(b)` and
    `b > min(a)`), iterated so bounds flow along inequality chains —
    arc consistency on the inequality graph,
  - hidden singles in every row and column,
  - naked subsets (identical candidate sets of size k in a unit remove
    those values from the rest of the unit).
- **MRV branching**: search splits on the unresolved cell with the
  fewest candidates, so propagation does almost all of the work and
  the search tree stays tiny even on sparse 8x8 puzzles.
- Row/column units and popcount / lowest-bit tables are precomputed
  once per grid size and cached across the batch.

## Run

Batch mode (grader): reads every `/input/<id>.in` (sorted) and writes
the solved grids to `/output/<id>.out`.

```sh
python3 main.py
```

Stdin mode (no `/input` files): reads the batch from stdin and writes
to stdout.

```sh
printf '1\n4 6\n0 0 0 0\n3 0 0 0\n4 0 0 0\n0 0 0 0\n0 0 0 1\n0 1 0 2\n0 2 0 3\n1 2 1 3\n2 3 2 2\n3 1 3 0\n' | python3 main.py
# 1 2 3 4
# 3 4 1 2
# 4 3 2 1
# 2 1 4 3
```

make.fun referral: j8zsssgk
