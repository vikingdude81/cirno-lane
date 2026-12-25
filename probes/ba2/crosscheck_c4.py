"""
B-A2 independent cross-check for Connect-4 (default 4x4, k=4).

Different algorithm AND different representation from connect4_solver.py:
  - connect4_solver.py: memoized DFS over the reachable game tree from the
    empty board; boards are tuples-of-column-tuples.
  - this script: full-graph backward induction (classic retrograde analysis).
    Enumerates EVERY gravity-valid board configuration (flat 2-bit-per-cell
    integer encoding), keeps parity-feasible boards (#X - #O in {0,1}), and
    resolves values by strictly decreasing piece count. The empty-board value
    aggregates only over the reachable subtree, so it equals the true game
    value; disagreement with the DFS solver would indicate a bug.

Deterministic, pure stdlib. Run:  python crosscheck_c4.py [w h k]
"""
from __future__ import annotations

import sys
import time
from itertools import product

X, O = 1, 2  # same constants as connect4_solver


def make_lines(w, h, k):
    """All k-in-a-row lines as tuples of (row, col) cells."""
    lines = []
    for r in range(h):                      # horizontal
        for c0 in range(w - k + 1):
            lines.append(tuple((r, c0 + i) for i in range(k)))
    for c in range(w):                      # vertical
        for r0 in range(h - k + 1):
            lines.append(tuple((r0 + i, c) for i in range(k)))
    for r0 in range(h - k + 1):             # diagonals (both directions)
        for c0 in range(w - k + 1):
            lines.append(tuple((r0 + i, c0 + i) for i in range(k)))
            lines.append(tuple((r0 + i, c0 + k - 1 - i) for i in range(k)))
    return lines


def col_options(h):
    """All gravity-valid column stacks for one column: (stack_int, x_count, y_count).
    Cell i occupies bits [2i, 2i+1] of stack_int; 1=X, 2=O."""
    by_len = [[] for _ in range(h + 1)]
    by_len[0] = [(0, 0, 0)]
    for L in range(1, h + 1):
        for si, xc, yc in by_len[L - 1]:
            by_len[L].append((si | (X << 2 * (L - 1)), xc + 1, yc))
            by_len[L].append((si | (O << 2 * (L - 1)), xc, yc + 1))
    return [o for L in range(h + 1) for o in by_len[L]]


def col_height(board, shift, h):
    """Height of the column starting at bit `shift` (bottom-aligned stack)."""
    t = board >> shift
    height = 0
    for _ in range(h):
        if t & 3:
            height += 1
            t >>= 2
        else:
            break
    return height


def solve_full_graph(w, h, k):
    t0 = time.perf_counter()
    lines = make_lines(w, h, k)
    bit = {(r, c): 2 * (r * w + c) for r in range(h) for c in range(w)}
    line_bits = [tuple(bit[cell] for cell in line) for line in lines]
    opts = col_options(h)
    col_w = 2 * h

    # enumerate every gravity-valid board; keep parity-feasible; group by piece count
    by_n = {}
    total = 0
    for combo in product(opts, repeat=w):
        board = 0
        x = y = 0
        for ci, (si, xc, yc) in enumerate(combo):
            board |= si << (ci * col_w)
            x += xc
            y += yc
        if x - y not in (0, 1):
            continue
        total += 1
        by_n.setdefault(x + y, []).append(board)
    print(f"  enumerated {total:,} parity-feasible boards "
          f"(raw gravity boards: {(2 ** (h + 1) - 1) ** w:,})")

    # backward induction by strictly decreasing piece count
    values = {}
    for n in range(w * h, -1, -1):
        mover = X if n % 2 == 0 else O
        for board in by_n.get(n, []):
            v = None
            # terminal: completed line?
            for shifts in line_bits:
                p = (board >> shifts[0]) & 3
                if p and all(((board >> s) & 3) == p for s in shifts[1:]):
                    v = 1 if p == X else -1
                    break
            if v is None and n == w * h:
                v = 0  # full board, no winner -> draw
            if v is None:
                best = None
                for c in range(w):
                    shift = c * col_w
                    height = col_height(board, shift, h)
                    if height >= h:
                        continue
                    nb = board | (mover << (shift + 2 * height))
                    cv = values[nb]  # child has n+1 pieces: already resolved
                    if best is None or (mover == X and cv > best) or (mover == O and cv < best):
                        best = cv
                v = best
            values[board] = v

    elapsed = time.perf_counter() - t0
    print(f"  full-graph retrograde: empty-board value (X) = {values[0]} "
          f"in {elapsed:.2f}s ({len(values):,} boards resolved)")
    return values[0]


def main():
    args = [int(a) for a in sys.argv[1:]] or [4, 4, 4]
    w, h, k = args
    print(f"full-graph retrograde cross-check: {w}x{h} connect-{k}")
    val = solve_full_graph(w, h, k)

    from connect4_solver import Connect4Solver
    s = Connect4Solver(w, h, k)
    t0 = time.perf_counter()
    dfs_val = s.solve()
    print(f"DFS memoized solver:               value(X) = {dfs_val} "
          f"in {time.perf_counter() - t0:.2f}s ({s.nodes:,} states)")
    if val == dfs_val:
        print("AGREE — result cross-validated by two independent algorithms")
        return 0
    print("DISAGREE — bug in one of the implementations", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())