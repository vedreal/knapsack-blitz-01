[![make.fun](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/competitions/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/vedreal/knapsack-blitz-01/rank.svg)](https://make.fun/competitions/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/vedreal/knapsack-blitz-01/reward.svg)](https://make.fun/competitions/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

# 0/1 Knapsack Blitz: Fastest Solver Wins

An exact 0/1 knapsack solver in Python 3.13 (standard library only) built
for speed. It reads a batch of cases from `/input/<id>.in` and writes one
optimal value per case to `/output/<id>.out`.

## Approach

Every case meets at least one of four bounds, each with a fast exact
method, and the solver picks the cheapest one per case:

| Bound | Method |
|---|---|
| total usable weight <= W | take everything, answer is the total value |
| n * W <= 2,000,000 | DP over capacities |
| n * total value <= 2,000,000 | DP over values (min weight per value) |
| n <= 30 | meet in the middle |

Both DPs run as a single list-comprehension pass per item (a `zip` of the
shifted and unshifted slices), which measured about 2-3x faster than a
two-pass slice version and about 1.3x faster than a plain Python loop on
the same cells. Dispatch uses the exact cell count each DP would touch
(`n * (size + 1)` minus the sum of item sizes). Meet in the middle
enumerates each half with a weight filter, keeps the Pareto frontier of
the first half, and binary-searches the best fitting complement for every
subset of the second half.

Two extra trims:

- Items heavier than `W` and zero-value items are dropped up front; they
  can never be part of an optimal solution.
- When many items share few distinct weights and the capacity is small
  (the 20,000-item, `W = 60` shape), only the `W // w` most valuable
  items of each weight class can ever be taken together, so the rest are
  dropped before the DP. This turns that case from ~1.2M cells into ~17K.

## Benchmarks

Measured on this machine (Python 3.12; the grader runs Python 3.13, so
treat the absolute numbers as indicative, not as the graded times) on
generated cases shaped like the hidden tests; all answers verified
against independent references (Pareto-frontier and plain-loop DP).
The kit's 4 public examples all pass, and repeat runs produce
byte-identical outputs.

| Case shape | Time |
|---|---|
| 1,500 small cases (N 1-12, W 0-60) | 13 ms total |
| 3 x 15,000 items, all fit (~0.95 MB input) | 122 ms wall incl. parse |
| 20,000 items, W = 4,000, 250 usable | 44 ms |
| 40 mixed cases | 101 ms wall incl. parse |
| 3 meet-in-the-middle cases (n = 26/28/30) | 84 ms |
| 1 case, N = 150, W = 8,000 | 76 ms |
| 1 case, 20,000 items, W = 60 | 10 ms |
| 20 cases, N 80-120, W 500-800 | 70 ms |
| 2 cases, N = 500, values 1-4 | 64 ms each |

End to end through `/input` / `/output`, the slowest hidden-test shape
measured about 218 ms wall against its 1.6 s cap. Correctness was
checked on 1,625 generated cases plus the kit's 4 public examples, with
zero mismatches against the independent references.

## Usage

```sh
python3 main.py            # reads /input/<id>.in, writes /output/<id>.out
python3 main.py in.txt out.txt   # local testing with explicit paths
```

## License

MIT. See [LICENSE](LICENSE).
