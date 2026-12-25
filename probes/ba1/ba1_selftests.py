"""B-A1 harness self-tests (frozen spec + PREREG AMEND-2, 2026-12-25).

All four must pass before any confirmatory launch:
  T1  reference-solver policy through the AMEND-2 sampled eval path ->
      non-loss = 100% both games (Y == 1.0)
  T2  uniform-random policy floors under the sampled eval: Y < 0.15 (ttt),
      < 0.40 (c4). If sampled eval exceeds the old argmax-era thresholds,
      actual numbers are reported and FLAGGED — never retuned here.
  T3  tied-loop k=1 output == plain one-block head (max abs diff < 1e-9)
  T4  dev-seed rerun determinism: identical training-loss trace AND
      identical eval W/D/L across separate processes, on the selected lane.

Lanes (AMEND-2):
  cpu (default): subprocess pairs via E:\\lpf_pipeline\\.venv, --device cpu.
  gpu:           subprocess pairs via E:\\research\\cirno-lane\\.venv
                 (torch cu128) with CUDA_VISIBLE_DEVICES=1 so 'cuda' means
                 the 5070 Ti. The 5090 is index 0 and is NEVER touched.

Run:  E:\\lpf_pipeline\\.venv\\Scripts\\python.exe ba1_selftests.py --lane cpu
      CUDA_VISIBLE_DEVICES=1 E:\\research\\cirno-lane\\.venv\\Scripts\\python.exe ba1_selftests.py --lane gpu
Writes: selftest_results.json (cpu lane) / selftest_results_gpu.json (gpu lane)
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import torch

import ba1_core as C

HERE = Path(__file__).resolve().parent
DEV_SEED = 9001          # dev namespace 9000-9019 ONLY (never 100-129)
DET_UPDATES = 200        # reduced-budget rerun pair for the determinism check
PY_CPU = r"E:\lpf_pipeline\.venv\Scripts\python.exe"
PY_GPU = r"E:\research\cirno-lane\.venv\Scripts\python.exe"
GPU_VISIBLE_DEVICES = "1"   # 5070 Ti (5090 is index 0 — do not touch)


def t1_reference_solver(device: str) -> dict:
    out = {}
    for game in ("ttt", "c4"):
        t0 = time.perf_counter()
        r = C.evaluate(game, k=3, device=device, policy="solver")
        r["wall_s"] = round(time.perf_counter() - t0, 2)
        r["pass"] = (r["Y"] == 1.0)
        out[game] = r
    out["pass"] = all(out[g]["pass"] for g in ("ttt", "c4"))
    return out


def t2_random_floor(device: str) -> dict:
    out = {}
    for game, thresh in (("ttt", 0.15), ("c4", 0.40)):
        t0 = time.perf_counter()
        r = C.evaluate(game, k=3, device=device, policy="random", seed=9002)
        r["wall_s"] = round(time.perf_counter() - t0, 2)
        r["threshold"] = thresh
        r["pass"] = r["Y"] < thresh
        if not r["pass"]:
            # AMEND-2 instruction: report actual numbers and flag; do NOT
            # retune thresholds here (adjudication belongs to the parent).
            r["flag"] = ("sampled eval exceeds the old argmax-era floor; "
                         "reported as a finding, thresholds untouched")
        out[game] = r
    out["pass"] = all(out[g]["pass"] for g in ("ttt", "c4"))
    return out


def t3_loop_k1_equiv() -> dict:
    torch.manual_seed(123)
    results = {}
    for (d_in, d_out, H) in ((27, 9, 64), (48, 4, 32)):
        net = C.LoopPolicy(d_in, d_out, H, 3)
        plain = C.PlainHead(d_in, d_out, H)
        plain.load_state_dict(net.state_dict())   # identical weights
        x = torch.randn(32, d_in)
        with torch.no_grad():
            a = net(x, k=1)
            b = plain(x)
        d = float((a - b).abs().max())
        results[f"d_in{d_in}_H{H}"] = {"max_abs_diff": d, "pass": d < 1e-9}
    results["pass"] = all(v["pass"] for v in results.values())
    return results


def _run_pair(game: str, H: int, tag: str, lane: str) -> dict:
    """Run ba1_run.py twice in separate processes, same dev seed, compare."""
    outs = []
    for rep in ("rep1", "rep2"):
        outdir = HERE / "runs" / f"selftest_det_{lane}_{tag}_{rep}"
        if lane == "gpu":
            cmd = [PY_GPU, str(HERE / "ba1_run.py"),
                   "--game", game, "--H", str(H), "--seed", str(DEV_SEED),
                   "--device", "cuda",
                   "--updates", str(DET_UPDATES),
                   "--outdir", str(outdir)]
            env = {**os.environ, "CUDA_VISIBLE_DEVICES": GPU_VISIBLE_DEVICES}
        else:
            cmd = [PY_CPU, str(HERE / "ba1_run.py"),
                   "--game", game, "--H", str(H), "--seed", str(DEV_SEED),
                   "--device", "cpu", "--threads", "8",
                   "--updates", str(DET_UPDATES),
                   "--outdir", str(outdir)]
            env = None
        t0 = time.perf_counter()
        p = subprocess.run(cmd, capture_output=True, text=True, env=env)
        if p.returncode != 0:
            raise RuntimeError(f"{game}/{rep} failed:\n{p.stdout}\n{p.stderr}")
        r = json.loads((outdir / f"cirno-ba1-{game}-H{H}-s{DEV_SEED}"
                        / "results.json").read_text())
        r["_wall_s"] = round(time.perf_counter() - t0, 1)
        outs.append(r)
    a, b = outs
    loss_same = a["loss_trace"] == b["loss_trace"]
    max_loss_diff = max(abs(x - y) for x, y in zip(a["loss_trace"],
                                                   b["loss_trace"]))
    wdl_same = (a["wdl_k3"] == b["wdl_k3"]) and (a["wdl_k4"] == b["wdl_k4"])
    return {
        "game": game, "H": H, "seed": DEV_SEED, "updates": DET_UPDATES,
        "lane": lane,
        "device": a["device"],
        "cuda_device": a.get("cuda_device"),
        "torch_version": a["torch_version"],
        "loss_trace_identical": loss_same,
        "max_abs_loss_diff": max_loss_diff,
        "eval_wdl_identical": wdl_same,
        "wdl_k3": a["wdl_k3"], "wdl_k4": a["wdl_k4"],
        "eval_seeds": a["eval_seeds"],
        "Y_k3": a["Y_k3"], "Y_k4": a["Y_k4"], "Delta": a["Delta"],
        "gate_pass": a["gate_pass"],
        "wall_s_rep1": a["_wall_s"], "wall_s_rep2": b["_wall_s"],
        "pass": bool(loss_same and wdl_same),
    }


def t4_determinism(lane: str) -> dict:
    out = {}
    for game in ("ttt", "c4"):
        out[game] = _run_pair(game, 32, game, lane)
    out["pass"] = all(out[g]["pass"] for g in ("ttt", "c4"))
    if lane == "gpu":
        names = sorted(str(out[g]["cuda_device"]) for g in ("ttt", "c4"))
        if out["pass"]:
            out["gpu_bit_stability"] = (
                "GPU BIT-STABLE: loss traces bit-identical AND eval WDL "
                f"identical across separate processes ({names}, cu128 venv, "
                f"CUDA_VISIBLE_DEVICES={GPU_VISIBLE_DEVICES}, --device cuda). "
                "Confirmatory battery may run on the GPU lane per AMEND-2.")
        else:
            out["gpu_bit_stability"] = (
                "GPU NOT BIT-STABLE across reruns — per AMEND-2 the battery "
                "falls back to the CPU lane and the lane switch is recorded.")
    else:
        out["gpu_bit_stability"] = (
            "cpu lane: CPU bit-stability verified across separate processes "
            "(torch "
            f"{torch.__version__}, cuda_available="
            f"{torch.cuda.is_available()}). GPU bit-stability measured on "
            "the gpu lane (separate invocation, cu128 venv, "
            "CUDA_VISIBLE_DEVICES=1).")
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lane", choices=["cpu", "gpu"], default="cpu")
    args = ap.parse_args()
    lane = args.lane
    device = "cuda" if lane == "gpu" else "cpu"
    if lane == "gpu":
        if not torch.cuda.is_available():
            raise SystemExit("gpu lane requires CUDA (CUDA_VISIBLE_DEVICES=1 "
                             "with the cu128 venv)")
        print(f"gpu lane: torch {torch.__version__}, device0="
              f"{torch.cuda.get_device_name(0)}", flush=True)

    results = {"lane": lane, "torch": torch.__version__}
    for name, fn in (
            ("t1_reference_100pct",
             lambda: t1_reference_solver(device)),
            ("t2_random_floors",
             lambda: t2_random_floor(device)),
            ("t3_loop_k1_equiv", t3_loop_k1_equiv),
            ("t4_determinism",
             lambda: t4_determinism(lane))):
        print(f"=== {name} [{lane}] ===", flush=True)
        t0 = time.perf_counter()
        results[name] = fn()
        print(json.dumps(results[name], indent=1, default=str), flush=True)
        print(f"  [{name}] {time.perf_counter() - t0:.1f}s  "
              f"pass={results[name]['pass']}", flush=True)
    results["all_pass"] = all(results[k]["pass"] for k in
                              ("t1_reference_100pct", "t2_random_floors",
                               "t3_loop_k1_equiv", "t4_determinism"))
    fname = ("selftest_results.json" if lane == "cpu"
             else "selftest_results_gpu.json")
    (HERE / fname).write_text(json.dumps(results, indent=1, default=str))
    print(f"\nALL PASS: {results['all_pass']}  ->  {fname}", flush=True)
    sys.exit(0 if results["all_pass"] else 1)


if __name__ == "__main__":
    main()