"""0/1 knapsack blitz solver.

Reads a batch of cases from /input/<id>.in and writes one answer per case
to /output/<id>.out.  Standard input is closed and standard output is not
read, so the file paths are the whole interface.  The two directories come
from MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR when the harness sets them
(the process driver points them at per-case directories), defaulting to
/input and /output.

Every case meets at least one of four bounds (usable = weight <= W):

  (1) n * W <= 2,000,000            -> DP over capacities
  (2) n * total value <= 2,000,000  -> DP over values (min weight)
  (3) n <= 30                      -> meet in the middle
  (4) total usable weight <= W      -> take everything

The solver picks the cheapest method per case, measured in the exact
number of cells each DP would touch.  Both DPs run as a single
list-comprehension pass per item (zip of the shifted and unshifted
slices), which is about 2-3x faster than a two-pass slice version and
about 1.3x faster than a plain Python loop on the same cells.
"""

import os
from bisect import bisect_right

INF = 10 ** 18


def solve_cap(items, W):
    """DP over capacities.  dp[c] = best value with weight at most c."""
    dp = [0] * (W + 1)
    for w, v in items:
        dp[w:] = [a if a >= b + v else b + v
                  for a, b in zip(dp[w:], dp[:W + 1 - w])]
    return dp[W]


def solve_val(items, W, tv):
    """DP over values.  dp[v] = least weight achieving value v."""
    dp = [INF] * (tv + 1)
    dp[0] = 0
    for w, v in items:
        dp[v:] = [a if a <= b + w else b + w
                  for a, b in zip(dp[v:], dp[:tv + 1 - v])]
    for v in range(tv, -1, -1):
        if dp[v] <= W:
            return v
    return 0


def solve_mitm(items, W):
    """Meet in the middle.  Split in halves, enumerate each half with a
    weight filter, keep the Pareto frontier of the first half, then for
    every subset of the second half take the best fitting complement
    with a binary search."""
    n = len(items)
    h = n // 2
    subs = [(0, 0)]
    for w, v in items[:h]:
        subs += [(sw + w, sv + v) for sw, sv in subs if sw + w <= W]
    subs.sort()
    ws = []
    vs = []
    best = -1
    for w, v in subs:
        if v > best:
            best = v
            ws.append(w)
            vs.append(v)
    subs_b = [(0, 0)]
    for w, v in items[h:]:
        subs_b += [(sw + w, sv + v) for sw, sv in subs_b if sw + w <= W]
    ans = 0
    for w, v in subs_b:
        i = bisect_right(ws, W - w) - 1
        if i >= 0:
            t = v + vs[i]
            if t > ans:
                ans = t
    return ans


def solve_case(items, W):
    """items: list of (weight, value) as read.  Returns the optimum."""
    usable = [(w, v) for w, v in items if w <= W and v > 0]
    n = len(usable)
    if n == 0 or W == 0:
        return 0
    tw = 0
    tv = 0
    for w, v in usable:
        tw += w
        tv += v
    if tw <= W:
        return tv
    if n == 1:
        return usable[0][1]

    # When many items share few distinct weights and the capacity is
    # small, most of them can never be taken together: per weight class
    # only the W // w most valuable items can appear in any feasible
    # solution, so drop the rest before the DP.
    if n >= 3000 and W <= 1000 and n // W >= 10:
        groups = {}
        for w, v in usable:
            g = groups.get(w)
            if g is None:
                groups[w] = [v]
            else:
                g.append(v)
        pruned = []
        for w, vals in groups.items():
            k = W // w
            if len(vals) > k:
                vals.sort(reverse=True)
                vals = vals[:k]
            pruned.extend((w, v) for v in vals)
        if len(pruned) < n:
            usable = pruned
            n = len(usable)
            tw = 0
            tv = 0
            for w, v in usable:
                tw += w
                tv += v

    # Exact cell counts each DP would touch: sum over items of the
    # slice length, which is (size + 1 - item size) per item.
    cap_cost = n * (W + 1) - tw
    val_cost = n * (tv + 1) - tv
    if n <= 34:
        h = n // 2
        mitm_cost = (1 << h) * 10 + (1 << (n - h)) * 10
    else:
        mitm_cost = 1 << 62
    if mitm_cost <= cap_cost and mitm_cost <= val_cost:
        return solve_mitm(usable, W)
    if cap_cost <= val_cost:
        return solve_cap(usable, W)
    return solve_val(usable, W, tv)


def main():
    import sys
    # The harness mounts the case input at /input and takes outputs from
    # /output; under the process driver those mounts arrive as env vars
    # naming per-case directories instead, so read them when set.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if len(sys.argv) > 1:
        in_path = sys.argv[1]
        out_path = sys.argv[2] if len(sys.argv) > 2 else None
    else:
        names = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
        if not names:
            raise SystemExit("no .in file found in " + in_dir)
        in_path = in_dir + "/" + names[0]
        out_path = out_dir + "/" + names[0][:-3] + ".out"
        os.makedirs(out_dir, exist_ok=True)
    with open(in_path, "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    t = nums[0]
    p = 1
    out = []
    for _ in range(t):
        n0 = nums[p]
        W = nums[p + 1]
        p += 2
        wlist = nums[p:p + 2 * n0:2]
        vlist = nums[p + 1:p + 2 * n0 + 1:2]
        p += 2 * n0
        out.append(str(solve_case(list(zip(wlist, vlist)), W)))
    text = "\n".join(out) + "\n"
    if out_path is None:
        sys.stdout.write(text)
    else:
        with open(out_path, "w") as f:
            f.write(text)


if __name__ == "__main__":
    main()
