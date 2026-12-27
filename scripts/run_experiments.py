#!/usr/bin/env python3
"""Chay thi nghiem va ghi CSV vao results/raw_<tag>.csv.

Vi du:
    python scripts/run_experiments.py --preset smoke            # chay nhanh kiem tra (~1 phut)
    python scripts/run_experiments.py --preset full             # chien dich day du (~20-40 phut)
    python scripts/run_experiments.py --preset full --only integrate
Nhom nen: cam sac, che do hieu nang cao, dong ung dung nen, khong dung may khi dang chay.
"""
import argparse
import csv
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import env_info  # noqa: E402
from experiment_io import HEADERS, campaign, file_record, validate_output  # noqa: E402

EXE = ".exe" if os.name == "nt" else ""
FUNCS = ["f1", "f2", "f3", "f4"]
PCPUS = [8]  # so CPU logic thuoc P-core (i5-12450H: 4 P-core x 2 = 8)

PRESETS = {
    "smoke": dict(
        reps=2, threads=[1, 2, 4], uniform_n=[100_000, 1_000_000], tols=[1e-6], K=256,
        studies=False, accuracy=False, dot_n=[100_000, 1_000_000], dot_naive_n=[100_000],
        dot_naive_threads=[2], cutoff=10,
    ),
    # kiem tra nhanh toan bo nhanh ma (gom nghien cuu K, cutoff, do chinh xac) voi quy mo nho
    "check": dict(
        reps=1, threads=[1, 2], uniform_n=[100_000], tols=[1e-6], K=64,
        studies=True, accuracy=True, dot_n=[100_000], dot_naive_n=[100_000],
        dot_naive_threads=[2], cutoff=8,
    ),
    # chay lai rieng chia deu N=1e8 (can nghi giua cac cau hinh de tranh giam xung do nhiet)
    "n1e8": dict(
        reps=5, threads=[1, 2, 4, 6, 8, 12], uniform_n=[100_000_000], tols=[], K=1024,
        studies=False, accuracy=False, dot_n=[1_000_000], dot_naive_n=[], dot_naive_threads=[1],
        cutoff=12,
    ),
    "full": dict(
        reps=5, threads=[1, 2, 4, 6, 8, 12], uniform_n=[1_000_000, 10_000_000, 100_000_000],
        tols=[1e-6, 1e-9, 1e-12], K=1024, studies=True, accuracy=True,
        dot_n=[1_000_000, 10_000_000, 100_000_000], dot_naive_n=[1_000_000, 10_000_000],
        dot_naive_threads=[1, 2, 4, 8], cutoff=12,
    ),
    # so sanh cong bang cac cach thich nghi tren cung cay chia doan K=1:
    # cach C (worklist) voi K=1 va cach B (task) do lai trong cung phien, chuan tuan tu K=1.
    # Chay voi --only integrate.
    "k1": dict(
        reps=5, threads=[1, 2, 4, 6, 8, 12], uniform_n=[], tols=[1e-9, 1e-12], K=1,
        studies=False, accuracy=False, dot_n=[], dot_naive_n=[], dot_naive_threads=[],
        cutoff=12, k1_only=True,
    ),
}



def _win_pin(proc, mask, high):
    """Windows: dat do uu tien cao va (tuy chon) affinity cho tien trinh vua tao.
    Can thiet tren CPU lai (P-core + E-core): neu khong, he dieu hanh co the chuyen luong sang
    E-core giua chung, lam thoi gian dao dong den ~3 lan (da quan sat tren i5-12450H)."""
    try:
        import ctypes
        k32 = ctypes.windll.kernel32
        h = int(proc._handle)
        if high:
            k32.SetPriorityClass(h, 0x00000080)  # HIGH_PRIORITY_CLASS
        if mask:
            k32.SetProcessAffinityMask(h, ctypes.c_size_t(mask))
    except Exception as e:  # noqa: BLE001
        print("Khong ghim duoc tien trinh:", e, file=sys.stderr)


def affinity_mask(threads, policy):
    """auto: <=8 luong -> CPU logic 0-7 (4 P-core x 2 luong HT cua i5-12450H); 12 luong -> tat ca.
    PCPUS la gia dinh cua may nhom, khong tu dong phat hien topology."""
    if policy == "none" or os.name != "nt":
        return 0
    n_p = PCPUS[0]
    n_all = os.cpu_count() or 12
    return (1 << (n_p if threads <= n_p else n_all)) - 1

def fmt(x):
    return f"{x:g}" if isinstance(x, float) else str(x)


def integrate_configs(p):
    """Tra ve danh sach (label, args)."""
    th, reps = p["threads"], p["reps"]
    K = p["K"]
    if p.get("k1_only"):
        for f in ("f2", "f3"):
            for tol in p["tols"]:
                yield "k1", ["--method", "adapt_seq", "--func", f, "--tol", tol, "--k", 1]
                for t in th:
                    yield "k1", ["--method", "adapt_worklist", "--func", f, "--tol", tol, "--k", 1,
                                 "--threads", t]
                    yield "k1", ["--method", "adapt_task", "--func", f, "--tol", tol, "--threads", t,
                                 "--cutoff", p["cutoff"]]
        return
    for f in FUNCS:
        # --- chia deu ---
        for n in p["uniform_n"]:
            yield "main", ["--method", "simpson_seq", "--func", f, "--n", n]
            yield "main", ["--method", "trap_seq", "--func", f, "--n", n]
            for t in th:
                yield "main", ["--method", "simpson_omp", "--func", f, "--n", n, "--threads", t,
                               "--sched", "static"]
        # --- thich nghi ---
        for tol in p["tols"]:
            yield "main", ["--method", "adapt_seq", "--func", f, "--tol", tol, "--k", K]
            yield "main", ["--method", "adapt_seq", "--func", f, "--tol", tol, "--k", 1]
            for t in th:
                for s, c in (("static", 0), ("dynamic", 1)):
                    yield "main", ["--method", "adapt_presplit", "--func", f, "--tol", tol,
                                   "--k", K, "--threads", t, "--sched", s, "--chunk", c]
                yield "main", ["--method", "adapt_worklist", "--func", f, "--tol", tol, "--k", K,
                               "--threads", t]
                yield "main", ["--method", "adapt_task", "--func", f, "--tol", tol, "--threads", t,
                               "--cutoff", p["cutoff"]]
    if p["studies"]:
        T = 8 if 8 in th else th[-1]
        # nghien cuu lich cho chia deu
        for f in ("f1", "f3"):
            n = 10_000_000
            for s, c in (("static", 0), ("dynamic", 10000), ("dynamic", 100), ("guided", 0)):
                yield "study_sched_uniform", ["--method", "simpson_omp", "--func", f, "--n", n,
                                              "--threads", T, "--sched", s, "--chunk", c]
        # nghien cuu K (do min cua phan hoach truoc) cho cach A va C
        for f in ("f2", "f3"):
            for kk in (4, 16, 64, 256, 1024, 4096, 16384):
                yield "study_k", ["--method", "adapt_seq", "--func", f, "--tol", 1e-9, "--k", kk]
                for s, c in (("static", 0), ("dynamic", 1)):
                    yield "study_k", ["--method", "adapt_presplit", "--func", f, "--tol", 1e-9,
                                      "--k", kk, "--threads", T, "--sched", s, "--chunk", c]
                yield "study_k", ["--method", "adapt_worklist", "--func", f, "--tol", 1e-9,
                                  "--k", kk, "--threads", T]
        # nghien cuu cutoff cua task
        for f in ("f2", "f3"):
            for cut in (0, 2, 4, 8, 12, 16, 20):
                yield "study_cutoff", ["--method", "adapt_task", "--func", f, "--tol", 1e-9,
                                       "--threads", T, "--cutoff", cut]
    if p["accuracy"]:
        # sai so theo so lan goi ham: chia deu va thich nghi (1 lan do la du)
        for f in FUNCS:
            for n in (1_000, 10_000, 100_000, 1_000_000, 10_000_000):
                yield "accuracy", ["--method", "simpson_seq", "--func", f, "--n", n]
                yield "accuracy", ["--method", "trap_seq", "--func", f, "--n", n]
            for tol in (1e-3, 1e-5, 1e-7, 1e-9, 1e-11):
                yield "accuracy", ["--method", "adapt_seq", "--func", f, "--tol", tol, "--k", 1]


def dot_configs(p):
    th = p["threads"]
    for n in p["dot_n"]:
        yield "main", ["--mode", "seq", "--n", n]
        for t in th:
            for m in ("omp_reduction", "omp_local_critical"):
                yield "main", ["--mode", m, "--n", n, "--threads", t]
    for n in p["dot_naive_n"]:  # atomic/critical tung phan tu: rat cham -> chi n nho
        for t in p["dot_naive_threads"]:
            for m in ("omp_atomic", "omp_critical"):
                yield "naive", ["--mode", m, "--n", n, "--threads", t]
        yield "naive", ["--mode", "seq", "--n", n]
    # do chinh xac voi du lieu ngau nhien
    T = 8 if 8 in th else th[-1]
    for m in ("seq", "omp_reduction", "omp_local_critical"):
        yield "accuracy_rand", ["--mode", m, "--n", min(10_000_000, p["dot_n"][-1]),
                                "--threads", T, "--data", "rand"]


def run_set(name, exe_name, configs, out_path, reps, warmup, extra_env, cooldown=0.0, shuffle_seed=None,
            affinity="auto", high=True):
    exe = ROOT / "build" / (exe_name + EXE)
    if not exe.exists():
        raise ValueError(f"Chua build: {exe} (chay `mingw32-make` hoac `make` truoc)")
    configs = list(configs)
    if shuffle_seed is not None:  # xao tron thu tu de lech thoi gian/nhiet khong trung voi so luong
        import random
        random.Random(shuffle_seed).shuffle(configs)
    if not configs:
        raise ValueError(f"{name}: khong co cau hinh")
    failures = []
    rows_written = 0
    t_start = time.time()
    with open(out_path, "w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(HEADERS[exe_name])
        for i, (label, args) in enumerate(configs, 1):
            r = 1 if label == "accuracy" else reps
            cmd = [str(exe), *map(fmt, args), "--label", label, "--reps", str(r),
                   "--warmup", "0" if label == "accuracy" else str(warmup), "--header"]
            thr = int(cmd[cmd.index("--threads") + 1]) if "--threads" in cmd else 1
            try:
                pr = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                      text=True, env=extra_env)
                if os.name == "nt":
                    _win_pin(pr, affinity_mask(thr, affinity), high)
                out_s, err_s = pr.communicate()
                if pr.returncode != 0:
                    raise ValueError(f"exit={pr.returncode}: {err_s.strip()}")
                rows = validate_output(out_s, exe_name, label, args, r)
            except (OSError, ValueError, csv.Error, KeyError) as exc:
                message = f"{' '.join(cmd)}: {exc}"
                failures.append(message)
                print(f"[LOI] {message}", file=sys.stderr)
            else:
                writer.writerows(rows)
                rows_written += len(rows)
                fh.flush()
            if cooldown > 0 and i < len(configs):
                time.sleep(cooldown)
            if i % 20 == 0 or i == len(configs):
                el = time.time() - t_start
                print(f"  [{name}] {i}/{len(configs)} cau hinh, {el:.0f}s", flush=True)
    print(f"[{name}] {len(configs) - len(failures)} dat, {len(failures)} loi; "
          f"{rows_written} dong CSV")
    if failures:
        raise ValueError(f"{name}: {len(failures)}/{len(configs)} cau hinh loi\n" +
                         "\n".join(failures))
    return file_record(out_path, len(configs), rows_written)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preset", choices=PRESETS, default="smoke")
    ap.add_argument("--only", choices=["integrate", "dot"], default=None)
    ap.add_argument("--tag", default=None, help="hau to ten file (mac dinh = ten preset)")
    ap.add_argument("--reps", type=int, default=None, help="so lan do (mac dinh theo preset; yeu cau >= 5)")
    ap.add_argument("--warmup", type=int, default=1)
    ap.add_argument("--cooldown", type=float, default=0.0, help="giay nghi giua cac cau hinh")
    ap.add_argument("--shuffle", type=int, default=None, help="hat giong xao tron thu tu cau hinh")
    ap.add_argument("--affinity", choices=["auto", "none"], default="auto",
                    help="auto: ghim vao P-core (Windows); none: khong ghim")
    ap.add_argument("--no-high-priority", action="store_true", help="khong nang do uu tien tien trinh")
    ap.add_argument("--bind", default=None, help="dat OMP_PROC_BIND (vd close/spread), ghi vao env.json")
    args = ap.parse_args()
    p = dict(PRESETS[args.preset])
    if args.reps is not None and args.reps <= 0:
        ap.error("--reps phai > 0")
    if args.warmup < 0 or not (0 <= args.cooldown < float("inf")):
        ap.error("--warmup va --cooldown phai >= 0 va huu han")
    if args.preset == "k1" and args.only != "integrate":
        ap.error("preset k1 yeu cau --only integrate")
    if args.reps is not None:
        p["reps"] = args.reps
    tag = args.tag or args.preset
    results = ROOT / "results"
    results.mkdir(exist_ok=True)
    env = os.environ.copy()
    if args.bind:
        env["OMP_PROC_BIND"] = args.bind
    info = env_info.collect()
    info["preset"] = args.preset
    info["reps"] = p["reps"]
    info["OMP_PROC_BIND_used"] = args.bind
    info["cooldown_s"] = args.cooldown
    info["affinity_policy"] = args.affinity
    info["high_priority"] = not args.no_high_priority
    info["shuffle_seed"] = args.shuffle
    print("Moi truong:", info["cpu"], "|", info["compiler"], "|", info["flags"])
    if p["reps"] < 5 and args.preset == "full":
        print("CANH BAO: de bai yeu cau moi cau hinh chay it nhat 5 lan.")

    try:
        with campaign(results, tag, info) as (stage, manifest):
            for kind, configs in (("integrate", integrate_configs), ("dot", dot_configs)):
                if args.only not in (None, kind):
                    continue
                out = stage / f"raw_{kind}_{tag}.csv"
                print(f"== {kind} -> {out.name}")
                manifest[out.name] = run_set(kind, kind, configs(p), out, p["reps"],
                                            args.warmup, env, args.cooldown, args.shuffle,
                                            args.affinity, not args.no_high_priority)
    except (OSError, ValueError) as exc:
        sys.exit(f"Chien dich that bai: {exc}")
    print("Xong. Chay: python scripts/analyze.py --tag", tag)


if __name__ == "__main__":
    main()
