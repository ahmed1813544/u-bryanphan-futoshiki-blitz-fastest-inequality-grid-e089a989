[![Futoshiki Blitz](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![Rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/ahmed1813544/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![Reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/ahmed1813544/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

# Futoshiki Blitz: Fastest Inequality Grid Solver

Entry for the [Futoshiki Blitz](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
bounty on [make.fun](https://make.fun).

`main.py` solves batches of Futoshiki puzzles as fast as possible: it fills
each N x N grid (N = 4..8) with the numbers 1..N so every row and column
holds each number once, every given number is kept, and every inequality
holds.

## How it runs

The grader runs `python3 -P -s main.py`. The program reads the batch from
`/input/<id>.in` (or `MAKEFUN_INPUT_DIR`) and writes the solved grids to
`/output/<id>.out` (or `MAKEFUN_OUTPUT_DIR`). Run by hand it reads stdin
and writes stdout, so the brief's sample check works:

```sh
python3 main.py < sample.txt | python3 check_sample.py
```

## Method

- Each cell's possible values are kept as a bitmask.
- Queue-driven constraint propagation: a cell reduced to one value
  removes that value from its row and column, and each inequality trims
  the bounds of both cells it joins (the smaller cell below the larger
  cell's largest value, the larger cell above the smaller cell's
  smallest value), carried through empty cells.
- Depth-first search branching on the cell with the fewest remaining
  values, smallest value first.
- Deterministic: repeated runs write byte-identical output.

## Local checks

All three public examples reproduce their reference outputs
byte-identically (`ex1-brief`, `ex2-edges`, `p1-practice`), and the
brief's sample check passes. On this machine the 31-puzzle practice
file solves in ~0.05 s including interpreter start-up, and a batch of
20 self-generated minimal-clue 8x8 puzzles in ~0.06 s, far inside the
1.9 s per-test cap.

## License

MIT — see [LICENSE](LICENSE).
