"""
B-A2 (cirno falsification battery) — feasibility probe.

Where does exact retrograde analysis stop being feasible?

For each Connect-4 config (W columns x H rows, k in a row, gravity on):
  1. reports two exact combinatorial upper bounds on the state space:
       raw    = (2^(H+1) - 1)^W     gravity-valid board configurations
       parity = exact DP count of boards with #X - #O in {0, 1}
                (necessary for reachability in real play; much tighter)
  2. runs the memoized retrograde solver under NODE_BUDGET / TIME_BUDGET_S.
     If a budget is exceeded, the probe reports nodes reached + elapsed time +
     the scaling trend instead of waiting for a full solve (per pre-registration).

Budget rationale: 6M states keeps worst-case memo RAM ~2.5-3 GB (fits the
~6 GB available), fully covers 4x5 (parity bound ~3.0M), and 5x5 (parity
bound ~172M) will be cut off — which is exactly the infeasibility evidence.

Deterministic: no randomness. Pure stdlib. No GPU, no network.

Run:  python feasibility_probe.py
"""
from __future__ import annotations

import json
import platform
import sys
import time
from math import comb

from connect4_solver import Connect4Solver, BudgetExceeded

NODE_BUDGET = 6_000_000
TIME_BUDGET_S = 1800.0
SOLVE_CONFIGS = [(4, 4, 4), (4, 5, 4), (5, 5, 4)]
BOUND_ONLY_CONFIGS = [(6, 6, 4), (7, 6, 4)]  # never run — infeasible by construction


def raw_bound(w, h):
    """Gravity-valid board configurations: each column is a bottom-aligned stack
    of length 0..h over {X, O} -> (2^(h+1) - 1) choices per column."""
    return (2 ** (h + 1) - 1) ** w


def parity_bound(w, h):
    """Exact count of gravity-valid boards with #X - #O in {0, 1}.

    DP over columns; a column stack with x X's and y O's (x+y = L <= h) can be
    arranged in C(L, x) ways. Boards outside this set are unreachable in real
    play (piece counts stay balanced within 1), so this tightly upper-bounds
    the reachable state space.
    """
    opt = {}
    for L in range(h + 1):
        for x in range(L + 1):
            opt[(x, L - x)] = comb(L, x)
    dp = {(0, 0): 1}
    for _ in range(w):
        ndp = {}
        for (x, y), c in dp.items():
            for (xi, yi), oc in opt.items():
                k = (x + xi, y + yi)
                ndp[k] = ndp.get(k, 0) + c * oc
        dp = ndp
    return sum(c for (x, y), c in dp.items() if x - y in (0, 1))


def run_config(w, h, k):
    s = Connect4Solver(w, h, k, node_budget=NODE_BUDGET, time_budget=TIME_BUDGET_S)

    def hook(nodes, elapsed):
        print(f"  [{w}x{h}] {nodes:>10,} states  {elapsed:8.1f}s", flush=True)

    s.progress_hook = hook
    t0 = time.perf_counter()
    status, value, err = "solved", None, None
    try:
        value = s.solve()
    except BudgetExceeded as e:
        status, err = "budget-exceeded", str(e)
    except MemoryError:
        status, err = "memory-error", "MemoryError (RAM exhausted)"
    elapsed = time.perf_counter() - t0

    rb, pb = raw_bound(w, h), parity_bound(w, h)
    sps = round(s.nodes / elapsed, 1) if elapsed > 0 else None
    rec = {
        "board": f"{w}x{h}",
        "k": k,
        "status": status,
        "game_value_x": value,
        "states_evaluated": s.nodes,
        "memo_entries": len(s.memo),
        "elapsed_s": round(elapsed, 2),
        "states_per_s": sps,
        "raw_bound": rb,
        "parity_bound": pb,
        "parity_bound_fraction_explored": round(s.nodes / pb, 6),
        "error": err,
    }
    if status != "solved":
        rec["trend_note"] = (
            f"cut off at {s.nodes:,} states ({elapsed:.1f}s, {sps:,}/s); full solve "
            f"needs >= {pb:,} parity-feasible boards -> extrapolated "
            f">= {pb / max(sps or 1, 1):,.0f}s at measured throughput, and the memo "
            f"would need ~{pb * 450 / 1e9:.0f} GB RAM at ~450 B/state"
        )
    return rec


def main():
    print(f"python {sys.version.split()[0]} | {platform.system()} | "
          f"budgets: {NODE_BUDGET:,} states / {TIME_BUDGET_S:.0f}s")

    bounds_only = []
    for w, h, k in BOUND_ONLY_CONFIGS:
        rb, pb = raw_bound(w, h), parity_bound(w, h)
        bounds_only.append({"board": f"{w}x{h}", "k": k, "raw_bound": rb,
                            "parity_bound": pb, "status": "bounds-only (not run)"})
        print(f"[{w}x{h}] bounds only: raw={rb:,}  parity-feasible={pb:,}")

    results = []
    for w, h, k in SOLVE_CONFIGS:
        print(f"\n=== solving {w}x{h} connect-{k} ===", flush=True)
        rec = run_config(w, h, k)
        results.append(rec)
        print(f"  -> {rec['status']}: value(X)={rec['game_value_x']}, "
              f"{rec['states_evaluated']:,} states in {rec['elapsed_s']}s "
              f"(parity bound {rec['parity_bound']:,})", flush=True)

    out = {
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "node_budget": NODE_BUDGET,
        "time_budget_s": TIME_BUDGET_S,
        "configs": results,
        "bounds_only": bounds_only,
    }
    print("\n" + json.dumps(out, indent=2))
    with open("feasibility_report.json", "w") as f:
        json.dump(out, f, indent=2)
    print("\nwrote feasibility_report.json")


if __name__ == "__main__":
    main()