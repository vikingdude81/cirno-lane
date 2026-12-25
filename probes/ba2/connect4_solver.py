"""
B-A2 (cirno falsification battery) — exact retrograde solver for Connect-4.

Board: w columns x h rows, gravity (pieces fall to the lowest empty cell),
first to align k in a row (horizontal / vertical / diagonal) wins. X moves first.

Zero learned parameters: the complete game-value table is computed from the
game rules alone via memoized backward induction (retrograde analysis) over
every reachable position. Board representation: tuple of w column tuples,
each column bottom-to-top, values X=1 / O=2. The player to move is implied by
piece parity, so the board tuple alone is the state key.

Value convention: +1 = X wins, 0 = draw, -1 = O wins (X's perspective).

Run:  python connect4_solver.py [w h k]    (defaults 4 4 4)
"""
from __future__ import annotations

import time

X, O = 1, 2

_DIRS = ((0, 1), (1, 0), (1, 1), (1, -1))


class BudgetExceeded(Exception):
    """Raised by the feasibility probe when a solve exceeds its budget."""


def wins_at(board, col, row, p, w, h, k):
    """True if the piece p at (row, col) completes k-in-a-row."""
    for dr, dc in _DIRS:
        cnt = 1
        r, c = row + dr, col + dc
        while 0 <= r < h and 0 <= c < w and r < len(board[c]) and board[c][r] == p:
            cnt += 1
            r += dr
            c += dc
        r, c = row - dr, col - dc
        while 0 <= r < h and 0 <= c < w and r < len(board[c]) and board[c][r] == p:
            cnt += 1
            r -= dr
            c -= dc
        if cnt >= k:
            return True
    return False


def board_winner(board, w, h, k):
    """Winner of a (possibly finished) board, or None."""
    for c in range(w):
        for r in range(len(board[c])):
            if wins_at(board, c, r, board[c][r], w, h, k):
                return board[c][r]
    return None


def player_to_move(board):
    pieces = sum(len(col) for col in board)
    return X if pieces % 2 == 0 else O


class Connect4Solver:
    """Memoized exact game-value computation; policy is exact."""

    def __init__(self, w=4, h=4, k=4, node_budget=None, time_budget=None):
        self.w = w
        self.h = h
        self.k = k
        self.memo = {}          # board tuple -> value for X
        self.nodes = 0          # distinct states evaluated (memo misses)
        self.calls = 0          # total value() calls
        self.node_budget = node_budget
        self.time_budget = time_budget
        self.t0 = None
        self.elapsed = None
        self.completed = False
        self.progress_hook = None  # optional callable(nodes, elapsed_s)
        self.empty = tuple(() for _ in range(w))

    def value(self, board):
        """Game value from X's perspective: +1 X wins, 0 draw, -1 O wins."""
        self.calls += 1
        m = self.memo
        if board in m:
            return m[board]
        self.nodes += 1
        if self.node_budget is not None and self.nodes > self.node_budget:
            raise BudgetExceeded(f"node budget {self.node_budget} exceeded")
        if self.time_budget is not None and time.perf_counter() - self.t0 > self.time_budget:
            raise BudgetExceeded(f"time budget {self.time_budget}s exceeded")
        if self.progress_hook is not None and self.nodes % 500_000 == 0:
            start = self.t0 if self.t0 is not None else 0.0
            self.progress_hook(self.nodes, time.perf_counter() - start)
        p = player_to_move(board)
        best = None
        legal = False
        for c in range(self.w):
            col = board[c]
            if len(col) >= self.h:
                continue
            legal = True
            row = len(col)
            nb = board[:c] + (col + (p,),) + board[c + 1:]
            if wins_at(nb, c, row, p, self.w, self.h, self.k):
                v = 1 if p == X else -1
            else:
                v = self.value(nb)
            if best is None or (p == X and v > best) or (p == O and v < best):
                best = v
        if not legal:
            best = 0  # full board, no win -> draw
        m[board] = best
        return best

    def best_move(self, board):
        """Optimal column for the player to move (lowest-index tie-break)."""
        p = player_to_move(board)
        best_v, best_c = None, None
        for c in range(self.w):
            col = board[c]
            if len(col) >= self.h:
                continue
            row = len(col)
            nb = board[:c] + (col + (p,),) + board[c + 1:]
            if wins_at(nb, c, row, p, self.w, self.h, self.k):
                v = 1 if p == X else -1
            else:
                v = self.value(nb)
            if best_v is None or (p == X and v > best_v) or (p == O and v < best_v):
                best_v, best_c = v, c
        if best_c is None:
            raise ValueError("no legal move")
        return best_c

    def solve(self):
        """Exact full solve of the empty-board position. Returns X-perspective value."""
        self.t0 = time.perf_counter()
        v = self.value(self.empty)
        self.elapsed = time.perf_counter() - self.t0
        self.completed = True
        return v


if __name__ == "__main__":
    import sys
    w, h, k = (int(x) for x in sys.argv[1:4]) if len(sys.argv) >= 4 else (4, 4, 4)
    s = Connect4Solver(w, h, k)
    v = s.solve()
    label = {1: "X (first player) wins", 0: "draw", -1: "O wins"}[v]
    print(f"Connect-{k} on {w}x{h} — exact retrograde solver (memoized backward induction)")
    print(f"game value (X perspective): {v}  ->  {label}")
    print(f"distinct states solved:     {s.nodes}")
    print(f"value() calls:              {s.calls}")
    print(f"elapsed:                    {s.elapsed:.2f}s")