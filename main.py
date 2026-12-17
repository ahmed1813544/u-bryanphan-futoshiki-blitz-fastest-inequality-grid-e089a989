"""Futoshiki Blitz: fastest inequality grid solver.

Reads a batch of Futoshiki puzzles (from /input/<id>.in, or from stdin
when run by hand) and writes the solved grids (to /output/<id>.out,
or to stdout when run by hand).

Method: bitmask domains per cell, queue-driven constraint propagation
(singleton values leave their row and column; each inequality trims
the bounds of both cells it joins), then depth-first search branching
on the cell with the fewest remaining values, smallest value first.
Deterministic: repeated runs write byte-identical output.
"""

import os
import sys


def propagate(dom, stack, peers, ineq, below, above):
    """Propagate domain shrinkages queued in `stack` (list used as stack).

    Returns False on contradiction, True otherwise. `dom` is mutated.
    """
    while stack:
        c = stack.pop()
        dc = dom[c]
        if dc == 0:
            return False
        # A single value leaves its row and column.
        if dc & (dc - 1) == 0:
            for p in peers[c]:
                dp = dom[p]
                if dp & dc:
                    nd = dp & ~dc
                    if nd == 0:
                        return False
                    dom[p] = nd
                    stack.append(p)
        # Inequalities: c < o trims c below max(o) and o above min(c);
        # c > o is the same with the roles swapped.
        for o, less in ineq[c]:
            do = dom[o]
            if less:
                mx = do.bit_length()
                nd = dc & below[mx]
                if nd != dc:
                    if nd == 0:
                        return False
                    dom[c] = nd
                    dc = nd
                    stack.append(c)
                mn = (dc & -dc).bit_length()
                nd = do & above[mn]
                if nd != do:
                    if nd == 0:
                        return False
                    dom[o] = nd
                    stack.append(o)
            else:
                mn = (do & -do).bit_length()
                nd = dc & above[mn]
                if nd != dc:
                    if nd == 0:
                        return False
                    dom[c] = nd
                    dc = nd
                    stack.append(c)
                mx = dc.bit_length()
                nd = do & below[mx]
                if nd != do:
                    if nd == 0:
                        return False
                    dom[o] = nd
                    stack.append(o)
    return True


def search(dom, peers, ineq, below, above):
    """Depth-first search; returns a solved domain list or None."""
    best = -1
    best_count = 99
    for i, d in enumerate(dom):
        bc = d.bit_count()
        if bc == 1:
            continue
        if bc < best_count:
            best_count = bc
            best = i
            if bc == 2:
                break
    if best < 0:
        return dom
    d = dom[best]
    while d:
        bit = d & -d
        d ^= bit
        nd = dom[:]
        nd[best] = bit
        if propagate(nd, [best], peers, ineq, below, above):
            r = search(nd, peers, ineq, below, above)
            if r is not None:
                return r
    return None


_STRUCT_CACHE = {}


def _structure(n):
    """Per-size tables shared by every puzzle of that size: row/column
    peers and the below/above bound masks. Built once, reused."""
    got = _STRUCT_CACHE.get(n)
    if got is not None:
        return got
    full = (1 << n) - 1
    peers = []
    for r in range(n):
        for c in range(n):
            ps = [r * n + cc for cc in range(n) if cc != c]
            ps += [rr * n + c for rr in range(n) if rr != r]
            peers.append(ps)
    below = [0] * (n + 2)
    above = [0] * (n + 2)
    for m in range(n + 2):
        below[m] = (1 << (m - 1)) - 1 if m >= 1 else 0
        above[m] = full ^ ((1 << m) - 1) if m < n else 0
    got = (peers, below, above)
    _STRUCT_CACHE[n] = got
    return got


def solve_puzzle(n, grid, cons):
    """Solve one puzzle. grid: n*n ints (0 empty). cons: (a, b) cell
    indices meaning grid[a] < grid[b]. Returns the solved grid list."""
    nn = n * n
    full = (1 << n) - 1
    dom = [full] * nn
    for i, v in enumerate(grid):
        if v:
            dom[i] = 1 << (v - 1)
    peers, below, above = _structure(n)
    ineq = [[] for _ in range(nn)]
    for a, b in cons:
        ineq[a].append((b, True))
        ineq[b].append((a, False))
    stack = [i for i in range(nn) if dom[i] != full or ineq[i]]
    if not propagate(dom, stack, peers, ineq, below, above):
        return None
    solved = search(dom, peers, ineq, below, above)
    if solved is None:
        return None
    return [d.bit_length() for d in solved]


def solve_bytes(data):
    nums = list(map(int, data.split()))
    pos = 0
    t = nums[pos]
    pos += 1
    out_lines = []
    for _ in range(t):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        nn = n * n
        grid = nums[pos:pos + nn]
        pos += nn
        cons = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            cons.append((r1 * n + c1, r2 * n + c2))
        solved = solve_puzzle(n, grid, cons)
        for r in range(n):
            out_lines.append(
                " ".join(str(v) for v in solved[r * n:(r + 1) * n]))
    return "\n".join(out_lines) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    in_path = None
    if os.path.isdir(in_dir):
        names = sorted(os.listdir(in_dir))
        if names:
            in_path = os.path.join(in_dir, names[0])
    if in_path is not None:
        with open(in_path, "rb") as f:
            data = f.read()
        text = solve_bytes(data)
        base = os.path.basename(in_path)
        stem = base[:-3] if base.endswith(".in") else base
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, stem + ".out"), "w") as f:
            f.write(text)
    else:
        sys.stdout.write(solve_bytes(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
