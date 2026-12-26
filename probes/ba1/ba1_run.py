"""B-A1 single-run driver (cirno falsification battery).

Trains one policy net under the frozen budget (4,000 updates x 32 games,
k_train=3, Adam 3e-4 constant, final checkpoint only), saves the checkpoint,
then evaluates it at k_infer in --k-eval (default 3,4) FROM THE SAME SAVED
CHECKPOINT and writes results.json.

Usage (dev/smoke):
  E:\\lpf_pipeline\\.venv\\Scripts\\python.exe ba1_run.py --game ttt --H 64 --seed 9000 --device cpu

Seed guard: seeds 100-129 (confirmatory namespace) are REFUSED unless
--confirmatory is passed. Dev/smoke seeds: 9000-9019.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import torch

import ba1_core as C


def main() -> None:
    ap = argparse.ArgumentParser(description="B-A1 frozen-budget run")
    ap.add_argument("--game", required=True, choices=["ttt", "c4"])
    ap.add_argument("--H", required=True, type=int, choices=[32, 64, 128, 256])
    ap.add_argument("--seed", required=True, type=int)
    ap.add_argument("--device", default="cpu",
                    help="cpu (default) or cuda[:N]; confirmatory lane may use "
                         "the cu128 venv later")
    ap.add_argument("--threads", type=int, default=8,
                    help="torch CPU threads (cpu device only; recorded per run)")
    ap.add_argument("--updates", type=int, default=C.FROZEN["updates"])
    ap.add_argument("--games-per-update", type=int,
                    default=C.FROZEN["games_per_update"])
    ap.add_argument("--k-eval", default="3,4",
                    help="comma-separated inference depths evaluated from the "
                         "same checkpoint (frozen estimand: 3,4)")
    ap.add_argument("--outdir", default=str(C.BA1_DIR / "runs"))
    ap.add_argument("--arm", default="ba1", help="arm id prefix for fleet ids (cosmetic; e.g. ba3)")
    ap.add_argument("--confirmatory", action="store_true",
                    help="explicit flag to allow confirmatory seeds 100-129 "
                         "(NOT used for dev/smoke)")
    args = ap.parse_args()

    # --- seed guard (frozen spec: 100-129 confirmatory-only) ---
    if not args.confirmatory and 100 <= args.seed <= 129:
        raise SystemExit(
            f"REFUSED: seed {args.seed} is in the confirmatory namespace "
            "100-129 (frozen spec). Dev/smoke must use 9000-9019.")

    if args.device == "cpu":
        torch.set_num_threads(args.threads)

    fleet = f"cirno-{args.arm}-{args.game}-H{args.H}-s{args.seed}"
    outdir = Path(args.outdir) / fleet
    outdir.mkdir(parents=True, exist_ok=True)
    k_list = [int(x) for x in args.k_eval.split(",")]

    print(f"[{fleet}] device={args.device} threads={torch.get_num_threads()} "
          f"torch={torch.__version__} updates={args.updates} "
          f"games/update={args.games_per_update} k_eval={k_list}", flush=True)

    # --- train (frozen budget, AMEND-2 A2'' opponent mixing) ---
    w0, c0 = time.perf_counter(), time.process_time()
    net, loss_trace, wdl_trace, train_wall = C.train(
        args.game, args.H, args.seed, device=args.device,
        updates=args.updates, games_per_update=args.games_per_update,
        progress_every=max(1, args.updates // 8))
    w1, c1 = time.perf_counter(), time.process_time()

    meta = dict(
        fleet_id=fleet, game=args.game, H=args.H, seed=args.seed,
        device=args.device, threads=torch.get_num_threads(),
        torch_version=torch.__version__, cuda_available=torch.cuda.is_available(),
        cuda_device=(torch.cuda.get_device_name(0)
                     if torch.cuda.is_available() else None),
        updates=args.updates, games_per_update=args.games_per_update,
        k_train=C.FROZEN["k_train"], lr=C.FROZEN["lr"], temp=C.FROZEN["temp"],
        protocol="AMEND-2",
        eval_temp=C.FROZEN["eval_temp"],
        opp_mix_p_current=C.FROZEN["opp_mix_p_current"],
        ring_size=C.FROZEN["ring_size"],
        gate_threshold=C.FROZEN["gate"][args.game],
        train_wall_s=train_wall,
        solver_hashes=C.reference_hashes(),
        confirmatory=args.confirmatory,
    )
    ckpt_path = outdir / "ckpt.pt"
    C.save_ckpt(ckpt_path, net, meta)

    # --- eval from the SAVED checkpoint (identical weights for all k;
    #     AMEND-2 A2' sampled tau=1.0, frozen CRN seeds shared across k) ---
    e0, ec0 = time.perf_counter(), time.process_time()
    res = C.evaluate_checkpoint(args.game, args.H, ckpt_path,
                                device=args.device, k_list=k_list)
    e1, ec1 = time.perf_counter(), time.process_time()

    wall_total = (w1 - w0) + (e1 - e0)
    cpu_total = (c1 - c0) + (ec1 - ec0)

    out = dict(
        meta,
        k_eval=k_list,
        Y_k3=res.get("Y_k3"), Y_k4=res.get("Y_k4"), Delta=res["Delta"],
        eval_seeds=res["eval_seeds"], eval_tau=res["eval_tau"],
        gate_pass=res.get("gate_pass"),
        gate_threshold=res.get("gate_threshold"),
        gate_rule=res["gate_rule"],
        wdl_k3=res["wdl_k3"], wdl_k4=res["wdl_k4"],
        wdl_summary=C.wdl_summary(wdl_trace),
        loss_trace=loss_trace,
        train_wall_s=w1 - w0, eval_wall_s=e1 - e0, wall_total_s=wall_total,
        cpu_time_s=cpu_total,
        effective_cores=cpu_total / max(wall_total, 1e-9),
        ckpt=str(ckpt_path),
    )
    (outdir / "results.json").write_text(json.dumps(out, indent=1))

    print(f"[{fleet}] DONE train={out['train_wall_s']:.1f}s "
          f"eval={out['eval_wall_s']:.1f}s total={wall_total:.1f}s "
          f"cores~{out['effective_cores']:.1f} "
          f"Y_k3={out['Y_k3']} Y_k4={out['Y_k4']} "
          f"gate_pass={out['gate_pass']}", flush=True)
    print(json.dumps({k: out[k] for k in
                      ("Y_k3", "Y_k4", "Delta", "gate_pass",
                       "wdl_k3", "wdl_k4", "eval_seeds")}, indent=1),
          flush=True)


if __name__ == "__main__":
    main()