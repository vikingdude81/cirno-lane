"""
B-A1 harness core — cirno falsification battery ("extra inference depth" claim).

Implements docs/HARNESS_BA1_SPEC.md (frozen 2026-12-25) + PREREG AMEND-2
(2026-12-25, A2'/A2''/A2'''):

- Games: tic-tac-toe 3x3 ("ttt") and Connect-4 4x4 ("c4"), vectorized/batched
  env stepping in torch (batched boards, batched legality masks, batched
  win detection). 4,000 updates x 32 self-play games per run (frozen budget).
- Policy net: input = 3 bitplanes (me / opponent / last-move) flattened;
  tied residual loop head:
      h0 = W_in x
      h_i = h_{i-1} + f_tied(h_{i-1}),  f_tied(h) = tanh(W_f h + b_f)
      logits = W_out h_k
  hidden width H in {32, 64, 128, 256}; k_train = 3 always.
- Training: self-play REINFORCE with AMEND-2 A2'' opponent mixing: within
  each update batch, each game's opponent is the current policy with prob
  0.5, else drawn uniformly from a ring buffer of the 5 most recent prior
  update checkpoints (state_dicts). Reward +1 win / 0 draw / -1 loss (from
  the perspective of the player who made the move), temperature 1.0 action
  sampling, Adam lr 3e-4 constant, final checkpoint only. All other
  hyperparameters unchanged (4,000 updates x 32 games).
- Eval (AMEND-2 A2'): SAMPLED policy actions at temperature tau=1.0 from the
  legality-masked softmax, 200 games per (checkpoint, k): 100 as X + 100 as
  O vs the frozen reference solver imported from probes/ba2 (exact optimal
  move by game value, lowest-index tie-break — UNCHANGED). The action-seed
  sequence is FROZEN per (checkpoint, seat) and SHARED across the k=3 and
  k=4 evaluations (common random numbers). Y = (wins + draws) / 200.
  Delta = Y(k_infer=4) - Y(k_infer=3), SAME checkpoint.
- Competence gate (AMEND-2 A2'''): gate_pass = Y(k=3) >= 0.25 (ttt) /
  0.375 (c4) under the sampled eval; recorded in results.json. Adjudication
  is NOT implemented here (parent task).

Reference solvers (imported, NOT rewritten): probes/ba2/ttt_solver.py
(TTTRetrogradeSolver.best_move) and probes/ba2/connect4_solver.py
(Connect4Solver.best_move). Both already expose best_move(board) -> action
with lowest-index tie-break, so no adapter is needed; only board-format
conversion (tensor board <-> solver tuple format) lives here.

Spec ambiguities resolved (see HARNESS_REPORT.md):
- f_tied = one linear+tanh block WITH bias; W_in and W_out are bias-free
  linear maps (spec formulas "h0 = W_in x" / "logits = W_out h_k" show no
  bias terms; "one hidden tanh layer H" is realized by the tied block).
- "last-move" bitplane = one-hot of the cell of the most recent move
  (absolute board coordinates), all zero before the first move.
- AMEND-2 A2' replaces the argmax eval with temperature-1.0 SAMPLED actions
  drawn by inverse CDF from a uniform stream frozen per (checkpoint, seat)
  and shared across k=3 and k=4 (common random numbers). The reference
  solver keeps its lowest-index (first-maximum) tiebreak, unchanged.
"""
from __future__ import annotations

import hashlib
import sys
import time
from pathlib import Path

import torch
import torch.nn as nn
import torch.nn.functional as F

BA1_DIR = Path(__file__).resolve().parent
BA2_DIR = BA1_DIR.parent / "ba2"
if str(BA2_DIR) not in sys.path:
    sys.path.insert(0, str(BA2_DIR))

from ttt_solver import TTTRetrogradeSolver  # noqa: E402
from connect4_solver import Connect4Solver  # noqa: E402

X, O, EMPTY = 1, 2, 0

FROZEN = dict(
    updates=4000,
    games_per_update=32,
    lr=3e-4,
    k_train=3,
    k_eval=(3, 4),
    n_per_seat=100,
    temp=1.0,
    # --- AMEND-2 (2026-12-25) ---
    eval_temp=1.0,           # A2': sampled policy actions, tau=1.0
    opp_mix_p_current=0.5,   # A2'': P(opponent = current policy) per game
    ring_size=5,             # A2'': ring buffer of prior-update checkpoints
    gate={"ttt": 0.25, "c4": 0.375},  # A2''': competence gate on Y(k=3)
)


def eval_action_seeds(game: str, H: int, seed: int) -> dict:
    """AMEND-2 A2': frozen action-seed sequence per (checkpoint, seat).

    Deterministic function of (game, H, run seed); the SAME seeds are used
    for the k=3 and k=4 evaluations of the checkpoint (common random
    numbers). Recorded verbatim in results.json.
    """
    h = hashlib.sha256(f"ba1-eval-seeds|{game}|{H}|{seed}".encode()).hexdigest()
    base = int(h[:12], 16) % (2**31 - 1)
    return {"X": base, "O": (base + 1) % (2**31 - 1)}


def frozen_uniforms(seeds: dict, n_per_seat: int, max_decisions: int,
                    device) -> dict:
    """Pre-drawn U[0,1) uniform stream per seat, frozen by `seeds`.

    Drawn on the CPU RNG (bit-stable across processes and lanes), then moved
    to `device`. Shape (n_per_seat, max_decisions): row = game within the
    seat, column = that game's t-th policy decision. Sharing the same stream
    across k=3 and k=4 gives common random numbers.
    """
    dev = torch.device(device)
    out = {}
    for seat in ("X", "O"):
        g = torch.Generator()
        g.manual_seed(int(seeds[seat]))
        out[seat] = torch.rand((n_per_seat, max_decisions), generator=g).to(dev)
    return out


def reference_hashes() -> dict:
    """SHA256 of the frozen reference solver files (recorded in run logs)."""
    out = {}
    for name in ("ttt_solver.py", "connect4_solver.py"):
        p = BA2_DIR / name
        out[name] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def _ttt_lines() -> torch.Tensor:
    return torch.tensor(
        [[0, 1, 2], [3, 4, 5], [6, 7, 8],
         [0, 3, 6], [1, 4, 7], [2, 5, 8],
         [0, 4, 8], [2, 4, 6]]
    )


def _line_indices(w: int, h: int, k: int) -> torch.Tensor:
    lines = []
    for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
        for r in range(h):
            for c in range(w):
                cells = [(r + dr * i, c + dc * i) for i in range(k)]
                if all(0 <= rr < h and 0 <= cc < w for rr, cc in cells):
                    lines.append([rr * w + cc for rr, cc in cells])
    return torch.tensor(lines)


# ----------------------------------------------------------------------------
# Batched environments (torch)
# ----------------------------------------------------------------------------

class TTTBatchEnv:
    """Vectorized 3x3 tic-tac-toe. State dict; all ops batched over games."""

    name = "ttt"
    n_actions = 9
    obs_dim = 27
    max_policy_decisions = 9  # upper bound on policy-seat decisions in one game

    def __init__(self, device):
        self.device = torch.device(device)
        self.lines = _ttt_lines().to(self.device)  # (8, 3)

    def reset(self, B: int) -> dict:
        d = self.device
        return {
            "board": torch.zeros((B, 9), dtype=torch.int8, device=d),
            "player": torch.full((B,), X, dtype=torch.int8, device=d),
            "last": torch.full((B,), -1, dtype=torch.long, device=d),
            "done": torch.zeros((B,), dtype=torch.bool, device=d),
            "winner": torch.zeros((B,), dtype=torch.int8, device=d),
        }

    def legal_mask(self, st: dict) -> torch.Tensor:
        return st["board"] == 0  # (B, 9) bool

    def observe(self, st: dict) -> torch.Tensor:
        """3 bitplanes (me / opponent / last-move), flattened -> (B, 27)."""
        b = st["board"].float()                      # (B, 9)
        p = st["player"].float()[:, None]            # (B, 1)
        me = (b == p).float()
        opp = (b == (3.0 - p)).float()
        last = st["last"]
        oh = F.one_hot(last.clamp(min=0), 9).float() * (last >= 0).float()[:, None]
        return torch.cat([me, opp, oh], dim=1)

    def step(self, st: dict, actions: torch.Tensor) -> None:
        """Apply actions for all not-done games (in place)."""
        rows = (~st["done"]).nonzero().squeeze(1)
        if rows.numel() == 0:
            return
        actions = actions.long()
        board = st["board"].clone()
        board[rows, actions[rows]] = st["player"][rows]
        st["board"] = board

        lv = board[:, self.lines]                                  # (B, 8, 3)
        mono = (lv == lv[:, :, :1]).all(dim=2) & (lv[:, :, 0] != 0)
        any_win = mono.any(dim=1)
        win_val = torch.zeros((board.shape[0],), dtype=torch.int8, device=self.device)
        if bool(any_win.any()):
            first = mono.float().argmax(dim=1)                     # first winning line
            wv = lv[torch.arange(board.shape[0], device=self.device), first, 0]
            win_val = torch.where(any_win, wv.to(torch.int8), win_val)

        full = (board != 0).all(dim=1)
        newly = (any_win | full) & (~st["done"])
        new_winner = torch.where(any_win, win_val, torch.zeros_like(win_val))
        st["winner"] = torch.where(newly, new_winner, st["winner"])
        st["done"] = st["done"] | newly

        last = st["last"].clone()
        last[rows] = actions[rows]
        st["last"] = last
        st["player"] = torch.where(st["done"], st["player"],
                                   (3 - st["player"]).to(torch.int8))


class C4BatchEnv:
    """Vectorized Connect-4 (w x h, gravity, k-in-a-row). Default 4x4x4."""

    name = "c4"
    n_actions = 4
    obs_dim = 48

    def __init__(self, device, w: int = 4, h: int = 4, k: int = 4):
        self.device = torch.device(device)
        self.w, self.h, self.k = w, h, k
        self.max_policy_decisions = self.w * self.h  # <= total cells per game
        self.lines = _line_indices(w, h, k).to(self.device)

    def reset(self, B: int) -> dict:
        d = self.device
        return {
            "board": torch.zeros((B, self.h, self.w), dtype=torch.int8, device=d),
            "heights": torch.zeros((B, self.w), dtype=torch.int8, device=d),
            "player": torch.full((B,), X, dtype=torch.int8, device=d),
            "last": torch.full((B,), -1, dtype=torch.long, device=d),
            "done": torch.zeros((B,), dtype=torch.bool, device=d),
            "winner": torch.zeros((B,), dtype=torch.int8, device=d),
        }

    def legal_mask(self, st: dict) -> torch.Tensor:
        return st["heights"] < self.h  # (B, w) bool

    def observe(self, st: dict) -> torch.Tensor:
        """3 bitplanes (me / opponent / last-move), flattened -> (B, 48)."""
        b = st["board"].float()                       # (B, h, w)
        p = st["player"].float()[:, None, None]       # (B, 1, 1)
        me = (b == p).float().flatten(1)
        opp = (b == (3.0 - p)).float().flatten(1)
        last = st["last"]
        oh = F.one_hot(last.clamp(min=0), self.h * self.w).float() \
            * (last >= 0).float()[:, None]
        return torch.cat([me, opp, oh], dim=1)

    def step(self, st: dict, actions: torch.Tensor) -> None:
        rows = (~st["done"]).nonzero().squeeze(1)
        if rows.numel() == 0:
            return
        board = st["board"].clone()
        heights = st["heights"].clone()
        a = actions[rows].long()
        r = heights[rows, a].long()                               # landing row
        board[rows, r, a] = st["player"][rows]
        heights[rows, a] = (r + 1).to(torch.int8)
        st["board"] = board
        st["heights"] = heights

        flat = board.flatten(1)                                # (B, h*w)
        lv = flat[:, self.lines]                               # (B, L, k)
        mono = (lv == lv[:, :, :1]).all(dim=2) & (lv[:, :, 0] != 0)
        any_win = mono.any(dim=1)
        win_val = torch.zeros((board.shape[0],), dtype=torch.int8, device=self.device)
        if bool(any_win.any()):
            first = mono.float().argmax(dim=1)
            wv = lv[torch.arange(board.shape[0], device=self.device), first, 0]
            win_val = torch.where(any_win, wv.to(torch.int8), win_val)

        full = (board != 0).all(dim=(1, 2))
        newly = (any_win | full) & (~st["done"])
        new_winner = torch.where(any_win, win_val, torch.zeros_like(win_val))
        st["winner"] = torch.where(newly, new_winner, st["winner"])
        st["done"] = st["done"] | newly

        last = st["last"].clone()
        last[rows] = r * self.w + actions[rows]
        st["last"] = last
        st["player"] = torch.where(st["done"], st["player"],
                                   (3 - st["player"]).to(torch.int8))


def make_env(game: str, device):
    if game == "ttt":
        return TTTBatchEnv(device)
    if game == "c4":
        return C4BatchEnv(device)
    raise ValueError(f"unknown game: {game}")


# ----------------------------------------------------------------------------
# Reference solver adapters (thin: format conversion only)
# ----------------------------------------------------------------------------

def make_solver(game: str):
    """Frozen reference solver. C4 is fully solved once up front (memo warm)."""
    if game == "ttt":
        return TTTRetrogradeSolver()
    if game == "c4":
        s = Connect4Solver(4, 4, 4)
        s.solve()  # warm the memo so later best_move calls are memo hits
        return s
    raise ValueError(f"unknown game: {game}")


def board_to_solver_ttt(board_row) -> tuple:
    return tuple(int(v) for v in board_row.tolist())


def board_to_solver_c4(env: C4BatchEnv, st: dict, b: int) -> tuple:
    heights = st["heights"][b]
    cols = []
    for c in range(env.w):
        hc = int(heights[c].item())
        cols.append(tuple(int(v) for v in st["board"][b, :hc, c].tolist()))
    return tuple(cols)


# ----------------------------------------------------------------------------
# Policy network: tied residual loop head
# ----------------------------------------------------------------------------

class LoopPolicy(nn.Module):
    """h0 = W_in x; h_i = h_{i-1} + tanh(W_f h_{i-1} + b_f); logits = W_out h_k.

    Single tied tanh block f (width H), weight-tied across iterations,
    residual connection. k_train = 3; k_infer swept at eval from the SAME
    weights (forward(x, k)).
    """

    def __init__(self, d_in: int, d_out: int, H: int, k_train: int = 3):
        super().__init__()
        self.k_train = k_train
        self.lin_in = nn.Linear(d_in, H, bias=False)   # W_in (no bias, per spec)
        self.tied = nn.Linear(H, H)                    # f_tied = tanh(W_f h + b_f)
        self.lin_out = nn.Linear(H, d_out, bias=False)  # W_out (no bias, per spec)

    def forward(self, x: torch.Tensor, k: int | None = None) -> torch.Tensor:
        k = self.k_train if k is None else k
        h = self.lin_in(x)
        for _ in range(k):
            h = h + torch.tanh(self.tied(h))
        return self.lin_out(h)


class PlainHead(nn.Module):
    """Independent implementation of the plain single-block head (no loop):
    logits = W_out (h0 + f_tied(h0)). Used only for self-test 3 (k=1
    equivalence of the loop head). Weight layout mirrors LoopPolicy."""

    def __init__(self, d_in: int, d_out: int, H: int):
        super().__init__()
        self.lin_in = nn.Linear(d_in, H, bias=False)
        self.tied = nn.Linear(H, H)
        self.lin_out = nn.Linear(H, d_out, bias=False)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        h0 = self.lin_in(x)
        h1 = h0 + torch.tanh(self.tied(h0))
        return self.lin_out(h1)


# ----------------------------------------------------------------------------
# Training: self-play REINFORCE, batched games
# ----------------------------------------------------------------------------

def _play_batch(env, net: LoopPolicy, opp_nets, B: int, k: int,
                is_current: torch.Tensor, slot: torch.Tensor,
                agent_x: torch.Tensor):
    """Play B self-play games with AMEND-2 A2'' opponent mixing (temp 1.0).

    is_current[b] True  -> game b is pure self-play: both seats are the
        current policy and ALL moves of the game are trainable.
    is_current[b] False -> game b's opponent is the frozen ring snapshot
        opp_nets[slot[b]] (no gradients); the current policy plays the agent
        seat agent_x[b] (X if True, O if False) and only the agent's moves
        are trainable.
    Returns (steps, outcome_x, winner). steps: per-step tuples
    (obs detached, logprob WITH grad [zero off agent rows], action, player,
    trainable-row mask).
    """
    st = env.reset(B)
    steps = []
    while not bool(st["done"].all()):
        mask = env.legal_mask(st)
        x = env.observe(st)
        player = st["player"]
        active = ~st["done"]
        # rows whose mover is the current (trainable) policy
        mover_is_agent = active & (is_current | ((player == X) == agent_x))
        opp_mask = active & ~mover_is_agent
        actions = torch.zeros((B,), dtype=torch.long, device=env.device)
        lp = torch.zeros((B,), device=env.device)
        ar = mover_is_agent.nonzero().squeeze(1)
        if ar.numel():
            logits = net(x[ar], k)
            masked = logits.masked_fill(~mask[ar], -1e9)
            logp = torch.log_softmax(masked, dim=1)
            a = torch.multinomial(logp.exp(), 1).squeeze(1)
            actions[ar] = a
            lp[ar] = logp.gather(1, a[:, None]).squeeze(1)
        if bool(opp_mask.any()):
            orows = opp_mask.nonzero().squeeze(1)
            with torch.no_grad():
                for j in range(len(opp_nets)):
                    sel = orows[slot[orows] == j]
                    if sel.numel():
                        lg = opp_nets[j](x[sel], k)
                        lg = lg.masked_fill(~mask[sel], -1e9)
                        actions[sel] = torch.multinomial(
                            torch.softmax(lg, dim=1), 1).squeeze(1)
        steps.append((x.detach(), lp, actions, player.clone(),
                      mover_is_agent.clone()))
        env.step(st, actions)

    winner = st["winner"]
    outcome = torch.where(
        winner == X,
        torch.ones_like(winner, dtype=torch.float32),
        torch.where(winner == O,
                    -torch.ones_like(winner, dtype=torch.float32),
                    torch.zeros_like(winner, dtype=torch.float32)),
    )
    return steps, outcome, winner


def _one_update(env, net, opt, opp_nets, B: int, k: int,
                is_current: torch.Tensor, slot: torch.Tensor,
                agent_x: torch.Tensor):
    steps, outcome, winner = _play_batch(env, net, opp_nets, B, k,
                                         is_current, slot, agent_x)
    lp = torch.stack([s[1] for s in steps])                        # (S, B) grad
    rew = torch.stack([torch.where(s[3] == X, outcome, -outcome)
                       for s in steps])                          # (S, B)
    weight = torch.stack([s[4].float() for s in steps])          # (S, B)
    denom = weight.sum().clamp(min=1.0)
    loss = -(lp * rew * weight).sum() / denom
    opt.zero_grad(set_to_none=True)
    loss.backward()
    opt.step()
    w = int((winner == X).sum().item())
    d = int((winner == EMPTY).sum().item())
    l = int((winner == O).sum().item())
    return float(loss.item()), (w, d, l)


def train(game: str, H: int, seed: int, device: str = "cpu",
          updates: int = FROZEN["updates"],
          games_per_update: int = FROZEN["games_per_update"],
          lr: float = FROZEN["lr"],
          k_train: int = FROZEN["k_train"],
          progress_every: int = 0):
    """Full frozen-budget training run with AMEND-2 A2'' opponent mixing.

    Ring buffer: after each update, a detached clone of the current weights
    is appended; at update u the opponent pool is the post-update state_dicts
    of updates max(0, u-5) .. u-1 (at most the 5 most recent). Update 0 has
    an empty pool -> pure self-play batch (frozen fallback). Per game the
    opponent is the current policy with prob FROZEN['opp_mix_p_current']
    (0.5), else a pool slot drawn uniformly; the agent seat of a mixed game
    is X with prob 0.5 (frozen choice; avoids training the policy on one
    seat only). Control draws are taken on the CPU RNG (lane-independent);
    action sampling uses the torch RNG of the compute device.
    Returns (net, loss_trace, wdl_trace, wall_seconds).
    """
    torch.manual_seed(seed)  # seeds CPU and CUDA generators
    env = make_env(game, device)
    net = LoopPolicy(env.obs_dim, env.n_actions, H, k_train).to(env.device)
    opt = torch.optim.Adam(net.parameters(), lr=lr)

    # A2'' ring buffer of prior-update checkpoints + frozen opponent copies
    ring: list = []
    opp_nets = []
    for _ in range(FROZEN["ring_size"]):
        on = LoopPolicy(env.obs_dim, env.n_actions, H, k_train).to(env.device)
        on.eval()
        for p in on.parameters():
            p.requires_grad_(False)
        opp_nets.append(on)

    loss_trace, wdl_trace = [], []
    t0 = time.perf_counter()
    B = games_per_update
    for u in range(updates):
        n_snap = len(ring)
        if n_snap == 0:
            is_current = torch.ones((B,), dtype=torch.bool)
            slot = torch.zeros((B,), dtype=torch.long)
            agent_x = torch.zeros((B,), dtype=torch.bool)
        else:
            is_current = torch.rand((B,)) < FROZEN["opp_mix_p_current"]
            slot = torch.randint(0, n_snap, (B,))
            agent_x = torch.rand((B,)) < 0.5
        is_current = is_current.to(env.device)
        slot = slot.to(env.device)
        agent_x = agent_x.to(env.device)
        for j in range(n_snap):
            opp_nets[j].load_state_dict(ring[j])
        loss, wdl = _one_update(env, net, opt, opp_nets, B, k_train,
                                is_current, slot, agent_x)
        loss_trace.append(loss)
        wdl_trace.append(wdl)
        ring.append({kk: vv.detach().clone()
                     for kk, vv in net.state_dict().items()})
        if len(ring) > FROZEN["ring_size"]:
            ring.pop(0)
        if progress_every and (u + 1) % progress_every == 0:
            el = time.perf_counter() - t0
            print(f"  [train] update {u+1}/{updates}  loss={loss:.4f}  "
                  f"wdl(X)={wdl}  elapsed={el:.1f}s", flush=True)
    wall = time.perf_counter() - t0
    return net, loss_trace, wdl_trace, wall


# ----------------------------------------------------------------------------
# Evaluation vs frozen reference solver
# ----------------------------------------------------------------------------

def evaluate(game: str, k: int, device: str = "cpu", net: LoopPolicy | None = None,
             policy: str = "net", n_per_seat: int = FROZEN["n_per_seat"],
             seed: int = 9000, seeds: dict | None = None,
             tau: float | None = None) -> dict:
    """200 games (policy as X 100 + policy as O 100) vs the reference solver.

    AMEND-2 A2' eval: policy actions are SAMPLED at temperature tau (frozen
    1.0) from the legality-masked softmax by inverse CDF on a uniform stream
    frozen per (checkpoint, seat); checkpoint evals pass the SAME `seeds`
    for k=3 and k=4 (common random numbers).

    policy: 'net' (trained net at loop depth k, sampled), 'solver' (the
    reference solver plays the policy seat too — self-test 1, deterministic),
    'random' (uniform over legal moves, sampled from the frozen stream —
    self-test 2). Returns dict(wins, draws, losses, Y, seat_wdl, tau, seeds).
    """
    tau = FROZEN["eval_temp"] if tau is None else tau
    env = make_env(game, device)
    solver = make_solver(game)
    B = 2 * n_per_seat
    st = env.reset(B)
    seat_is_x = torch.cat([
        torch.ones(n_per_seat, dtype=torch.bool, device=env.device),
        torch.zeros(n_per_seat, dtype=torch.bool, device=env.device),
    ])
    if policy in ("net", "random"):
        if seeds is None:  # standalone eval (self-tests): derive deterministically
            seeds = eval_action_seeds(game, 0, seed)
        U = frozen_uniforms(seeds, n_per_seat,
                            env.max_policy_decisions, env.device)
        dec = torch.zeros((B,), dtype=torch.long, device=env.device)

    def solver_actions(rows: torch.Tensor) -> torch.Tensor:
        acts = torch.zeros((len(rows),), dtype=torch.long, device=env.device)
        for i, b in enumerate(rows.tolist()):
            if game == "ttt":
                sb = board_to_solver_ttt(st["board"][b])
            else:
                sb = board_to_solver_c4(env, st, b)
            acts[i] = solver.best_move(sb)
        return acts

    with torch.no_grad():
        while not bool(st["done"].all()):
            mask = env.legal_mask(st)
            player = st["player"]
            active = ~st["done"]
            policy_rows = active & ((player == X) == seat_is_x)  # rows where policy moves
            ref_rows = active & ~((player == X) == seat_is_x)
            actions = torch.zeros((B,), dtype=torch.long, device=env.device)

            if bool(policy_rows.any()):
                pr = policy_rows.nonzero().squeeze(1)
                if policy == "net":
                    x = env.observe(st)
                    logits = net(x, k)
                    masked = logits.masked_fill(~mask, -1e9)
                    probs = torch.softmax(masked[pr] / tau, dim=1)
                elif policy == "random":
                    probs = mask[pr].float()
                    probs = probs / probs.sum(dim=1, keepdim=True)
                elif policy == "solver":
                    actions[pr] = solver_actions(pr)
                else:
                    raise ValueError(policy)
                if policy in ("net", "random"):
                    # frozen uniform for this game's t-th policy decision
                    gg = pr % n_per_seat
                    dd = dec[pr]
                    u = torch.where(pr < n_per_seat,
                                    U["X"][gg, dd], U["O"][gg, dd])
                    cdf = torch.cumsum(probs, dim=1)
                    cdf = cdf / cdf[:, -1:].clamp_min(1e-30)  # cdf[-1] == 1.0
                    # first action index with cdf > u  ==  #(cdf <= u);
                    # zero-probability (illegal) cdf flats are skipped, so the
                    # pick is always legal and idx < n_actions always. clamp
                    # guards the float edge case cdf[-1] < u_max.
                    actions[pr] = (cdf <= u[:, None]).sum(dim=1).clamp(
                        max=int(env.n_actions) - 1)
                    dec[pr] = dd + 1

            if bool(ref_rows.any()):
                actions[ref_rows] = solver_actions(ref_rows.nonzero().squeeze(1))

            env.step(st, actions)

    winner = st["winner"]
    pol_win = ((seat_is_x & (winner == X)) | ((~seat_is_x) & (winner == O)))
    draws = winner == EMPTY
    losses = ~(pol_win | draws)
    n_w, n_d, n_l = int(pol_win.sum()), int(draws.sum()), int(losses.sum())
    assert n_w + n_d + n_l == B, (n_w, n_d, n_l, B)

    def seat_wdl(sl: slice) -> dict:
        pw = int(pol_win[sl].sum())
        dw = int(draws[sl].sum())
        ll = int(losses[sl].sum())
        return {"wins": pw, "draws": dw, "losses": ll,
                "Y": (pw + dw) / (pw + dw + ll)}

    return {"wins": n_w, "draws": n_d, "losses": n_l,
            "Y": (n_w + n_d) / B,
            "seat_wdl": {"X": seat_wdl(slice(0, n_per_seat)),
                         "O": seat_wdl(slice(n_per_seat, B))},
            "tau": tau, "seeds": seeds, "n_per_seat": n_per_seat}


def evaluate_checkpoint(game: str, H: int, ckpt_path: str | Path,
                        device: str = "cpu",
                        k_list=FROZEN["k_eval"]) -> dict:
    """Eval a saved final checkpoint at each k in k_list from SAME weights.

    AMEND-2: the eval action seeds are frozen per (checkpoint, seat) from
    (game, H, run seed) and SHARED across all k in k_list (common random
    numbers); they are recorded verbatim. Competence gate (A2'''):
    gate_pass = Y(k=3) >= FROZEN['gate'][game]; recorded, not adjudicated.
    """
    ckpt = torch.load(ckpt_path, map_location=device, weights_only=False)
    meta = ckpt["meta"]
    assert meta["game"] == game and meta["H"] == H
    env = make_env(game, device)
    net = LoopPolicy(env.obs_dim, env.n_actions, H, meta["k_train"]).to(env.device)
    net.load_state_dict(ckpt["state_dict"])
    net.eval()
    seeds = eval_action_seeds(game, H, int(meta["seed"]))
    out = {"meta": meta,
           "eval_seeds": seeds,
           "eval_tau": FROZEN["eval_temp"],
           "gate_threshold": FROZEN["gate"][game],
           "gate_rule": "gate_pass = Y_k3 >= gate_threshold (AMEND-2 A2''')"}
    for k in k_list:
        res = evaluate(game, k, device=device, net=net, seeds=seeds)
        out[f"Y_k{k}"] = res["Y"]
        out[f"wdl_k{k}"] = res
    out["Delta"] = out[f"Y_k{k_list[-1]}"] - out[f"Y_k{k_list[0]}"]
    gate_key = "Y_k3" if "Y_k3" in out else f"Y_k{k_list[0]}"
    out["gate_key"] = gate_key
    out["gate_pass"] = bool(out[gate_key] >= FROZEN["gate"][game])
    return out


def save_ckpt(path: str | Path, net: LoopPolicy, meta: dict) -> None:
    torch.save({"state_dict": net.state_dict(), "meta": meta}, str(path))


def wdl_summary(wdl_trace, frac: float = 0.1) -> dict:
    """Start / middle / end summary of self-play X-perspective W/D/L rates."""
    n = len(wdl_trace)
    m = max(1, int(n * frac))
    out = {}
    for label, seg in (("start", wdl_trace[:m]),
                       ("mid", wdl_trace[n // 2 - m // 2: n // 2 - m // 2 + m]),
                       ("end", wdl_trace[-m:])):
        W = sum(s[0] for s in seg)
        D = sum(s[1] for s in seg)
        L = sum(s[2] for s in seg)
        tot = max(1, W + D + L)
        out[label] = {"W": W / tot, "D": D / tot, "L": L / tot, "games": tot}
    return out