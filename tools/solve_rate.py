"""Small calculator for solve-rate bands. Standard library only.

A question is often judged by how many of n independent attempts a model gets right, and it passes when that
count falls in a band (eg 2 to 6 of 10). This script answers two questions.

band: if each attempt is right with probability p, how likely is the count to land in the band?
    python3 tools/solve_rate.py band --p 0.35 --n 10 --lo 2 --hi 6
    python3 tools/solve_rate.py band --n 10 --lo 2 --hi 6         # table over p

replay: given the values a solver actually used for a hidden quantity (one number per line, from earlier full
attempts), what share falls inside the scoring window [lo, hi), and what does that predict for the band?
    python3 tools/solve_rate.py replay values.txt --window 12.31 12.47 --n 10 --lo 2 --hi 6

The replay assumes each attempt draws its value from the pooled list. In practice it tends to underpredict:
solvers read the answer bins and pull their values toward the one that scores (see docs/multi-agent-workflow.md).
"""
import argparse
import math
import sys


def pmf(k, n, p):
    return math.comb(n, k) * p**k * (1 - p) ** (n - k)


def in_band(p, n, lo, hi):
    return sum(pmf(k, n, p) for k in range(lo, hi + 1))


def wilson(x, m, z=1.96):
    if m == 0:
        return 0.0, 1.0
    ph = x / m
    d = 1 + z * z / m
    c = (ph + z * z / (2 * m)) / d
    h = z * math.sqrt(ph * (1 - ph) / m + z * z / (4 * m * m)) / d
    return max(0.0, c - h), min(1.0, c + h)


def cmd_band(a):
    if a.p is not None:
        print(f"p = {a.p:.3f}: P({a.lo}..{a.hi} of {a.n}) = {in_band(a.p, a.n, a.lo, a.hi):.3f}")
        return
    print(f"p      P({a.lo}..{a.hi} of {a.n})   P(<{a.lo})   P(>{a.hi})")
    for i in range(1, 20):
        p = i / 20
        below = sum(pmf(k, a.n, p) for k in range(0, a.lo))
        above = sum(pmf(k, a.n, p) for k in range(a.hi + 1, a.n + 1))
        print(f"{p:.2f}   {in_band(p, a.n, a.lo, a.hi):.3f}            {below:.3f}    {above:.3f}")


def cmd_replay(a):
    vals = []
    with open(a.values) as f:
        for line in f:
            line = line.split("#")[0].strip()
            if line:
                vals.append(float(line))
    if not vals:
        sys.exit("no values read")
    w0, w1 = a.window
    hits = sum(w0 <= v < w1 for v in vals)
    p = hits / len(vals)
    l, u = wilson(hits, len(vals))
    print(f"{hits} of {len(vals)} pooled values inside [{w0}, {w1}): p-hat = {p:.3f} (95% {l:.3f}-{u:.3f})")
    print(f"P({a.lo}..{a.hi} of {a.n}) at p-hat = {in_band(p, a.n, a.lo, a.hi):.3f}")
    counts = {}
    for v in vals:
        counts[v] = counts.get(v, 0) + 1
    top, c = max(counts.items(), key=lambda t: t[1])
    if c > 1:
        rest = [v for v in vals if v != top]
        if rest:
            pr = sum(w0 <= v < w1 for v in rest) / len(rest)
            print(f"most common value {top} ({c} times); without it p-hat = {pr:.3f}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("band")
    b.add_argument("--p", type=float)
    r = sub.add_parser("replay")
    r.add_argument("values")
    r.add_argument("--window", type=float, nargs=2, required=True, metavar=("LO", "HI"))
    for s in (b, r):
        s.add_argument("--n", type=int, required=True, help="attempts per question")
        s.add_argument("--lo", type=int, required=True, help="lowest passing count")
        s.add_argument("--hi", type=int, required=True, help="highest passing count")
    a = ap.parse_args()
    cmd_band(a) if a.cmd == "band" else cmd_replay(a)


if __name__ == "__main__":
    main()
