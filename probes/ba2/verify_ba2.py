"""
B-A2 (cirno falsification battery) — verification script.

Plays each exact solver against:
  (a) perfect mirror play (vertical-axis mirroring of the opponent's last move,
      deterministic fallback when the mirror cell/column is occupied), and
  (b) 500 random-move opponents (uniform over legal moves, fixed seeds).

Reports win/draw/loss from the solver's perspective, alternates solver colors,
and runs independent sanity cross-checks (naive no-memo minimax on small boards,
self-play consistency with the computed game value).

Deterministic: all randomness comes from random.Random(SEED + game_index) with
SEED = 20261224 (pre-registration date). Pure stdlib. No GPU, no network.

Run:  python verify_ba2.py
"""
from __future__ import annotations

import json
import random
import sys
import time

from ttt_solver import (TTTRetrogradeSolver, X, O, EMPTY, winner,
                        legal_moves, player_to_move, is_full)
from connect4_solver import (Connect4Solver, board_winner, wins_at,
                             player_to_move as c4_player_to_move,
                             X as CX, O as CO)

SEED = 20261224
N_GAMES = 500


# --------------------------------------------------------------------------
# Independent naive minimax (no memoization) — cross-checks the retrograde
# machinery on boards small enough for brute force.
# --------------------------------------------------------------------------
def ttt_naive(board):
    w = winner(board)
    if w is not None:
        return 1 if w == X else -1
    if is_full(board):
        return 0
    p = player_to_move(board)
    best = None
    for i in legal_moves(board):
        nb = board[:i] + (p,) + board[i + 1:]
        v = ttt_naive(nb)
        if best is None or (p == X and v > best) or (p == O and v < best):
            best = v
    return best


def c4_naive(board, w, h, k):
    win = board_winner(board, w, h, k)
    if win is not None:
        return 1 if win == X else -1
    if sum(len(c) for c in board) == w * h:
        return 0
    p = c4_player_to_move(board)
    best = None
    for c in range(w):
        col = board[c]
        if len(col) >= h:
            continue
        nb = board[:c] + (col + (p,),) + board[c + 1:]
        v = c4_naive(nb, w, h, k)
        if best is None or (p == X and v > best) or (p == O and v < best):
            best = v
    return best


# --------------------------------------------------------------------------
# Opponent bots
# --------------------------------------------------------------------------
def ttt_mirror_move(board, last_opp):
    """Mirror the opponent's last move across the vertical axis; deterministic
    fallback (center, then first empty) when the mirror cell is taken."""
    if last_opp is not None:
        r, c = divmod(last_opp, 3)
        m = r * 3 + (2 - c)
        if board[m] == EMPTY:
            return m
    if board[4] == EMPTY:
        return 4
    return next(i for i in range(9) if board[i] == EMPTY)


def c4_mirror_move(board, last_opp, w, h):
    """Mirror the opponent's last column (c -> w-1-c); fallback: first
    non-full column in index order."""
    if last_opp is not None:
        m = w - 1 - last_opp
        if len(board[m]) < h:
            return m
    return next(c for c in range(w) if len(board[c]) < h)


# --------------------------------------------------------------------------
# Game loops — outcome strings are from the solver's perspective
# --------------------------------------------------------------------------
def ttt_play(solver, opp, solver_is_x, rng=None):
    board = (EMPTY,) * 9
    last_opp = None
    solver_color = X if solver_is_x else O
    while True:
        p = player_to_move(board)
        if p == solver_color:
            move = solver.best_move(board)
        elif opp == "mirror":
            move = ttt_mirror_move(board, last_opp)
        else:
            move = rng.choice(legal_moves(board))  # type: ignore[union-attr]
        if p != solver_color:
            last_opp = move
        board = board[:move] + (p,) + board[move + 1:]
        w = winner(board)
        if w is not None:
            return "win" if w == solver_color else "loss"
        if is_full(board):
            return "draw"


def c4_play(solver, opp, solver_is_x, rng=None):
    board = solver.empty
    last_opp = None
    solver_color = CX if solver_is_x else CO
    while True:
        p = c4_player_to_move(board)
        if p == solver_color:
            move = solver.best_move(board)
        elif opp == "mirror":
            move = c4_mirror_move(board, last_opp, solver.w, solver.h)
        else:
            move = rng.choice([c for c in range(solver.w) if len(board[c]) < solver.h])  # type: ignore[union-attr]
        if p != solver_color:
            last_opp = move
        board = board[:move] + (board[move] + (p,),) + board[move + 1:]
        w = board_winner(board, solver.w, solver.h, solver.k)
        if w is not None:
            return "win" if w == solver_color else "loss"
        if sum(len(c) for c in board) == solver.w * solver.h:
            return "draw"


def tally(results):
    return {o: results.count(o) for o in ("win", "draw", "loss")}


def main():
    t_start = time.perf_counter()
    out = {"seed": SEED, "n_random_games": N_GAMES, "checks": {}, "games": {}}

    # ---- build solvers ----------------------------------------------------
    ttt = TTTRetrogradeSolver()
    c4 = Connect4Solver(4, 4, 4)
    c4_value = c4.solve()
    out["checks"]["ttt_solver"] = {
        "raw_positions": ttt.raw_positions,
        "canonical_positions": ttt.canonical_positions,
        "game_value_x": ttt.initial_value,
        "solve_seconds": round(ttt.solve_seconds, 3),
    }
    out["checks"]["c4_4x4_solver"] = {
        "game_value_x": c4_value,
        "states": c4.nodes,
        "solve_seconds": round(c4.elapsed or 0.0, 3),
    }

    # ---- sanity cross-checks ---------------------------------------------
    # 1) naive minimax agrees with retrograde table on small boards
    naive_ttt = ttt_naive((EMPTY,) * 9)
    out["checks"]["ttt_naive_minimax_value"] = naive_ttt
    assert naive_ttt == ttt.initial_value, "TTT retrograde != naive minimax"

    s333 = Connect4Solver(3, 3, 3)
    v333 = s333.solve()
    n333 = c4_naive(s333.empty, 3, 3, 3)
    out["checks"]["c4_3x3_crosscheck"] = {"retrograde": v333, "naive": n333}
    assert v333 == n333, "3x3k3 retrograde != naive minimax"

    s344 = Connect4Solver(3, 4, 4)
    v344 = s344.solve()
    n344 = c4_naive(s344.empty, 3, 4, 4)
    out["checks"]["c4_3x4_crosscheck"] = {"retrograde": v344, "naive": n344}
    assert v344 == n344, "3x4k4 retrograde != naive minimax"

    # 2) self-play: solver vs solver must reproduce the computed game value
    #    (solver plays X; value +1 -> win, 0 -> draw, -1 -> loss)
    def self_play_ttt():
        board = (EMPTY,) * 9
        while True:
            p = player_to_move(board)
            i = ttt.best_move(board)
            board = board[:i] + (p,) + board[i + 1:]
            w = winner(board)
            if w is not None:
                return "X" if w == X else "O"
            if is_full(board):
                return "draw"

    def self_play_c4(solver):
        board = solver.empty
        while True:
            p = c4_player_to_move(board)
            c = solver.best_move(board)
            board = board[:c] + (board[c] + (p,),) + board[c + 1:]
            w = board_winner(board, solver.w, solver.h, solver.k)
            if w is not None:
                return "X" if w == X else "O"
            if sum(len(col) for col in board) == solver.w * solver.h:
                return "draw"

    sp_ttt = self_play_ttt()
    sp_c4 = self_play_c4(c4)
    out["checks"]["self_play"] = {
        "ttt": sp_ttt,
        "c4_4x4": sp_c4,
        "c4_value_x": c4_value,
    }
    assert sp_ttt == "draw", "TTT self-play should be a draw"
    c4_sp_expected = "X" if c4_value == 1 else ("O" if c4_value == -1 else "draw")
    assert sp_c4 == c4_sp_expected, f"C4 self-play {sp_c4} != value-implied {c4_sp_expected}"

    # ---- games: mirror -----------------------------------------------------
    out["games"]["ttt_mirror_solver_x"] = ttt_play(ttt, "mirror", True)
    out["games"]["ttt_mirror_solver_o"] = ttt_play(ttt, "mirror", False)
    out["games"]["c4_mirror_solver_x"] = c4_play(c4, "mirror", True)
    out["games"]["c4_mirror_solver_o"] = c4_play(c4, "mirror", False)

    # ---- games: 500 random opponents --------------------------------------
    ttt_rand, c4_rand = [], []
    for i in range(N_GAMES):
        rng = random.Random(SEED + i)
        solver_is_x = (i % 2 == 0)
        ttt_rand.append(ttt_play(ttt, "random", solver_is_x, rng))
        c4_rand.append(c4_play(c4, "random", solver_is_x, rng))

    ttt_t, c4_t = tally(ttt_rand), tally(c4_rand)
    out["games"]["ttt_random_500"] = {
        **ttt_t,
        "win_rate": round(ttt_t["win"] / N_GAMES, 4),
        "non_loss_rate": round((ttt_t["win"] + ttt_t["draw"]) / N_GAMES, 4),
    }
    out["games"]["c4_random_500"] = {
        **c4_t,
        "win_rate": round(c4_t["win"] / N_GAMES, 4),
        "non_loss_rate": round((c4_t["win"] + c4_t["draw"]) / N_GAMES, 4),
    }

    # ---- invariants --------------------------------------------------------
    all_outcomes = ttt_rand + c4_rand + list(out["games"].values())
    losses = all_outcomes.count("loss")
    out["checks"]["solver_never_loses"] = (losses == 0)
    if losses:
        print(f"FAIL: solver lost {losses} game(s) — exact play must never lose", file=sys.stderr)

    out["elapsed_seconds"] = round(time.perf_counter() - t_start, 2)

    print(json.dumps(out, indent=2))
    with open("verify_ba2_results.json", "w") as f:
        json.dump(out, f, indent=2)
    print("\nwrote verify_ba2_results.json")


if __name__ == "__main__":
    main()