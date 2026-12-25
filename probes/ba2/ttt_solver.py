"""
B-A2 (cirno falsification battery) — exact retrograde solver for 3x3 tic-tac-toe.

Zero learned parameters: the complete game-value table is computed from the game
rules alone (Zermelo-style retrograde analysis), with D4 symmetry reduction.

Method
------
1. Enumerate every position reachable by legal play (BFS from the empty board;
   terminal positions are not expanded).
2. Process positions in strictly decreasing piece count. Symmetries preserve
   piece count, and the image of a reachable position under any board symmetry
   is itself reachable, so each canonical representative is resolved from its
   children before its parents are resolved (true retrograde/backward induction).
3. Store values only for canonical positions (D4 = 8 symmetries of the square);
   the policy evaluates children through the canonical table, so play is exact.

Value convention: +1 = X (first player) wins, 0 = draw, -1 = O wins.

Run:  python ttt_solver.py
"""
from __future__ import annotations

import time

X, O, EMPTY = 1, 2, 0

LINES = ((0, 1, 2), (3, 4, 5), (6, 7, 8),
         (0, 3, 6), (1, 4, 7), (2, 5, 8),
         (0, 4, 8), (2, 4, 6))


def _symmetries():
    """The 8 elements of D4 as index permutations of the 3x3 board (i = r*3 + c)."""
    perms, seen = [], set()
    for flip_r in (0, 1):
        for flip_c in (0, 1):
            for tr in (0, 1):
                perm = []
                for r in range(3):
                    for c in range(3):
                        rr, cc = r, c
                        if flip_r:
                            rr = 2 - rr
                        if flip_c:
                            cc = 2 - cc
                        if tr:
                            rr, cc = cc, rr
                        perm.append(rr * 3 + cc)
                perm = tuple(perm)
                if perm not in seen:
                    seen.add(perm)
                    perms.append(perm)
    return perms


PERMS = _symmetries()


def apply_perm(perm, board):
    return tuple(board[perm[i]] for i in range(9))


def canonical(board):
    """Canonical representative of the board's D4 orbit (lexicographic minimum)."""
    return min(apply_perm(p, board) for p in PERMS)


def winner(board):
    for a, b, c in LINES:
        v = board[a]
        if v != EMPTY and v == board[b] == board[c]:
            return v
    return None


def is_full(board):
    return all(v != EMPTY for v in board)


def legal_moves(board):
    return [i for i in range(9) if board[i] == EMPTY]


def player_to_move(board):
    pieces = sum(1 for v in board if v != EMPTY)
    return X if pieces % 2 == 0 else O


def enumerate_positions():
    """BFS over the legal game tree. Returns {board: piece_count}."""
    start = (EMPTY,) * 9
    positions = {start: 0}
    frontier = [start]
    while frontier:
        nxt = []
        for b in frontier:
            if winner(b) is not None or is_full(b):
                continue
            p = player_to_move(b)
            n = positions[b]
            for i in legal_moves(b):
                nb = b[:i] + (p,) + b[i + 1:]
                if nb not in positions:
                    positions[nb] = n + 1
                    nxt.append(nb)
        frontier = nxt
    return positions


class TTTRetrogradeSolver:
    """Exact game-value table over canonical positions; policy is exact."""

    def __init__(self):
        self.t0 = time.perf_counter()
        self.positions = enumerate_positions()
        self.canon = {b: canonical(b) for b in self.positions}
        self.values = {}   # canonical board -> value for X (+1 / 0 / -1)
        self.nodes = 0     # child evaluations during retrograde pass
        done = set()
        # Strictly decreasing piece count; every canonical child (n+1 pieces)
        # is resolved before any parent (n pieces) is touched.
        for b in sorted(self.positions, key=lambda b: -self.positions[b]):
            cb = self.canon[b]
            if cb in done:
                continue
            done.add(cb)
            n = self.positions[b]
            w = winner(cb)
            if w is not None:
                self.values[cb] = 1 if w == X else -1
                continue
            if n == 9:
                self.values[cb] = 0
                continue
            p = player_to_move(cb)
            best = None
            for i in legal_moves(cb):
                nb = cb[:i] + (p,) + cb[i + 1:]
                v = self.values[self.canon[nb]]
                self.nodes += 1
                if best is None or (p == X and v > best) or (p == O and v < best):
                    best = v
            self.values[cb] = best
        self.solve_seconds = time.perf_counter() - self.t0
        self.raw_positions = len(self.positions)
        self.canonical_positions = len(self.values)
        self.initial_value = self.values[canonical((EMPTY,) * 9)]

    def value(self, board):
        cb = canonical(board)
        if cb in self.values:
            return self.values[cb]
        raise KeyError(f"position not in solved table: {board}")

    def best_move(self, board):
        """Optimal cell index for the player to move (lowest-index tie-break)."""
        p = player_to_move(board)
        best_v, best_i = None, None
        for i in legal_moves(board):
            nb = board[:i] + (p,) + board[i + 1:]
            v = self.value(nb)
            if best_v is None or (p == X and v > best_v) or (p == O and v < best_v):
                best_v, best_i = v, i
        if best_i is None:
            raise ValueError("no legal move")
        return best_i


if __name__ == "__main__":
    s = TTTRetrogradeSolver()
    print("3x3 tic-tac-toe — exact retrograde solver (D4 symmetry reduction)")
    print(f"reachable positions (raw):        {s.raw_positions}")
    print(f"canonical positions (solved):     {s.canonical_positions}")
    print(f"symmetry compression:             {s.raw_positions / s.canonical_positions:.2f}x")
    print(f"child evaluations:                {s.nodes}")
    print(f"solve time:                       {s.solve_seconds:.3f}s")
    print(f"game value (X perspective):       {s.initial_value}  (0 = draw, as expected)")
    print(f"optimal opening move (cell idx):  {s.best_move((EMPTY,) * 9)}")