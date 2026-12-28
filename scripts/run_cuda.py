#!/usr/bin/env python3
"""Chay thi nghiem ban GPU (CUDA) va ghi CSV vao results/raw_{integrate,dot}_cuda_<tag>.csv.

    scripts\\build_cuda.bat                       # bien dich truoc
    python scripts/run_cuda.py --tag cuda         # ~3-5 phut
    python scripts/analyze_cuda.py --tag cuda

Moi tien trinh duoc ghim vao P-core, uu tien cao (giong run_experiments.py). Chuan tuan tu
(simpson_seq, adapt_seq, dot seq) duoc chay lai bang chinh ban bien dich MSVC trong cung lan do.
"""
import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import env_info  # noqa: E402
from run_experiments import run_set  # noqa: E402
from experiment_io import campaign  # noqa: E402

FUNCS = ["f1", "f2", "f3", "f4"]


def integrate_configs(block):
    for n in [1_000_000, 10_000_000, 100_000_000]:
        for f in FUNCS:
            yield "cuda", ["--method", "simpson_seq", "--func", f, "--n", n]
            yield "cuda", ["--method", "simpson_cuda", "--func", f, "--n", n, "--block", block]
    for f in ["f2", "f3", "f4"]:
        for tol in [1e-6, 1e-9, 1e-12]:
            for k in [1, 1024]:
                yield "cuda", ["--method", "adapt_seq", "--func", f, "--tol", tol, "--k", k]
                yield "cuda", ["--method", "adapt_cuda", "--func", f, "--tol", tol, "--k", k, "--block", block]
    # nghien cuu kich thuoc khoi
    for b in [64, 128, 256, 512, 1024]:
        for f in ["f1", "f2"]:
            yield "cuda_block", ["--method", "simpson_cuda", "--func", f, "--n", 100_000_000, "--block", b]


def dot_configs(block):
    for n in [1_000_000, 10_000_000, 100_000_000]:
        yield "cuda", ["--mode", "seq", "--n", n]
        for m in ["cuda_reduce", "cuda_block_atomic"]:
            yield "cuda", ["--mode", m, "--n", n, "--block", block]
    for n in [1_000_000, 10_000_000]:
        yield "cuda", ["--mode", "cuda_atomic", "--n", n, "--block", block]


def gpu_info():
    try:
        q = subprocess.run(["nvidia-smi", "--query-gpu=name,driver_version,memory.total,clocks.max.sm,power.limit",
                            "--format=csv,noheader"], capture_output=True, text=True, timeout=20).stdout.strip()
        nv = Path(os.environ.get("CUDA_PATH", r"C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.8")) / "bin" / "nvcc.exe"
        v = subprocess.run([str(nv) if nv.exists() else "nvcc", "--version"], capture_output=True, text=True, timeout=20).stdout.strip().splitlines()
        return {"gpu_query": q, "nvcc": v[-1] if v else ""}
    except Exception as e:  # noqa: BLE001
        return {"gpu_error": str(e)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="cuda")
    ap.add_argument("--reps", type=int, default=5)
    ap.add_argument("--block", type=int, default=256)
    ap.add_argument("--only", choices=["integrate", "dot"], default=None)
    args = ap.parse_args()
    if args.reps <= 0:
        ap.error("--reps phai > 0")
    if not 32 <= args.block <= 1024 or args.block % 32:
        ap.error("--block phai la boi cua 32, tu 32 den 1024")
    res = ROOT / "results"
    info = env_info.collect()
    info.update(gpu_info())
    info["reps"] = args.reps
    info["block"] = args.block
    info["nvcc_flags"] = "-O2 -std=c++17 -arch=sm_89 -fmad=false -Xcompiler /fp:precise (MSVC 14.44)"
    print("GPU:", info.get("gpu_query"), "|", info.get("nvcc"))
    env = os.environ.copy()
    try:
        with campaign(res, args.tag, info) as (stage, manifest):
            for kind, configs in (("integrate", integrate_configs), ("dot", dot_configs)):
                if args.only not in (None, kind):
                    continue
                out = stage / f"raw_{kind}_{args.tag}.csv"
                exe = kind + "_cuda"
                manifest[out.name] = run_set(exe, exe, configs(args.block), out,
                                            args.reps, 1, env)
    except (OSError, ValueError) as exc:
        sys.exit(f"Chien dich CUDA that bai: {exc}")
    print("Xong. Chay: python scripts/analyze_cuda.py --tag", args.tag)


if __name__ == "__main__":
    main()
