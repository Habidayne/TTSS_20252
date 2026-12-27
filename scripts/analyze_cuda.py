#!/usr/bin/env python3
"""Tong hop ket qua GPU: median/IQR, speedup so voi tuan tu cung lan do (MSVC) va so voi
ban tuan tu / OpenMP tot nhat cua cac bo do CPU (mac dinh pinned2 va k1, bien dich GCC).

    python scripts/analyze_cuda.py --tag cuda [--cpu-tag pinned2] [--k1-tag k1]
Dau ra: results/summary_{integrate,dot}_<tag>.csv, results/compare_cuda_<tag>.csv
"""
import argparse
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze import summarize  # noqa: E402

from experiment_io import verify_campaign

ROOT = Path(__file__).resolve().parents[1]
GPU2SEQ = {"simpson_cuda": "simpson_seq", "adapt_cuda": "adapt_seq"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="cuda")
    ap.add_argument("--cpu-tag", default="pinned2")
    ap.add_argument("--k1-tag", default="k1")
    a = ap.parse_args()
    res = ROOT / "results"
    try:
        verify_campaign(res, a.tag)
    except (OSError, ValueError, KeyError) as exc:
        raise SystemExit(f"Khong phan tich: {exc}") from None
    sys.stdout.reconfigure(encoding="utf-8")
    rows = []

    # ---------------- tich phan
    ri = res / f"raw_integrate_{a.tag}.csv"
    if ri.exists():
        d = pd.read_csv(ri)
        keys = ["label", "method", "func", "n", "tol", "k", "threads"]
        s = summarize(d, keys, extra=("evals", "abs_err", "t_init_s"))
        s.to_csv(res / f"summary_integrate_{a.tag}.csv", index=False)
        cpu = []
        for t in (a.cpu_tag, a.k1_tag):
            p = res / f"summary_integrate_{t}.csv"
            if p.exists():
                c = pd.read_csv(p)
                cpu.append(c[c["label"].isin(["main", "k1"])])
        cpu = pd.concat(cpu) if cpu else pd.DataFrame()
        main = s[s["label"] == "cuda"]
        for _, r in main[main["method"].isin(GPU2SEQ)].iterrows():
            same = (main["func"] == r.func) & (main["n"] == r.n) & (main["tol"] == r.tol) & (main["k"] == r.k)
            seq = main[same & (main["method"] == GPU2SEQ[r.method])]
            row = dict(kind="integrate", method=r.method, func=r.func, n=r.n, tol=r.tol, k=r.k,
                       t_gpu=r["median"], iqr_rel=r["iqr"] / r["median"], evals=r["evals_median"],
                       abs_err=r["abs_err_median"],
                       t_seq_msvc=seq["median"].iloc[0] if len(seq) else float("nan"))
            row["speedup_vs_seq_msvc"] = row["t_seq_msvc"] / r["median"]
            if len(cpu):
                if r.method == "simpson_cuda":
                    c = cpu[(cpu["func"] == r.func) & (cpu["n"] == r.n)]
                    cs = c[c["method"] == "simpson_seq"]
                    co = c[c["method"] == "simpson_omp"]
                else:
                    c = cpu[(cpu["func"] == r.func) & (cpu["tol"] == r.tol) & (cpu["k"] == r.k)]
                    cs = c[c["method"] == "adapt_seq"]
                    co = c[c["method"].isin(["adapt_worklist", "adapt_presplit", "adapt_task"])]
                row["t_seq_gcc"] = cs["median"].min() if len(cs) else float("nan")
                if len(co):
                    b = co.loc[co["median"].idxmin()]
                    row["t_omp_best"] = b["median"]
                    row["omp_best"] = f"{b['method']} {int(b['threads'])} luong"
                row["speedup_vs_seq_gcc"] = row["t_seq_gcc"] / r["median"]
                row["gpu_vs_omp_best"] = row.get("t_omp_best", float("nan")) / r["median"]
            rows.append(row)
        blk = s[s["label"] == "cuda_block"][["func", "threads", "median", "iqr"]]
        if len(blk):
            print("\nNghien cuu kich thuoc khoi (simpson_cuda, N=1e8), thoi gian median (s):")
            print(blk.pivot(index="threads", columns="func", values="median").to_string())

    # ---------------- tich vo huong
    rd = res / f"raw_dot_{a.tag}.csv"
    if rd.exists():
        d = pd.read_csv(rd)
        s = summarize(d, ["label", "mode", "data", "n", "threads"], extra=("t_copy_s", "t_init_s", "rel_err"))
        s.to_csv(res / f"summary_dot_{a.tag}.csv", index=False)
        cpu = res / f"summary_dot_{a.cpu_tag}.csv"
        cpu = pd.read_csv(cpu) if cpu.exists() else pd.DataFrame()
        for _, r in s[s["mode"] != "seq"].iterrows():
            seq = s[(s["mode"] == "seq") & (s["n"] == r.n) & (s["data"] == r.data)]
            row = dict(kind="dot", method=r["mode"], n=r.n, t_gpu=r["median"], iqr_rel=r["iqr"] / r["median"],
                       t_copy=r["t_copy_s_median"], rel_err=r["rel_err_median"],
                       t_seq_msvc=seq["median"].iloc[0] if len(seq) else float("nan"))
            row["speedup_vs_seq_msvc"] = row["t_seq_msvc"] / r["median"]
            row["speedup_incl_copy"] = row["t_seq_msvc"] / (r["median"] + row["t_copy"])
            if len(cpu):
                c = cpu[(cpu["n"] == r.n) & (cpu["data"] == r.data) & (cpu["label"] == "main")]
                cs, co = c[c["mode"] == "seq"], c[c["mode"] == "omp_reduction"]
                row["t_seq_gcc"] = cs["median"].min() if len(cs) else float("nan")
                if len(co):
                    b = co.loc[co["median"].idxmin()]
                    row["t_omp_best"] = b["median"]
                    row["omp_best"] = f"omp_reduction {int(b['threads'])} luong"
                row["speedup_vs_seq_gcc"] = row["t_seq_gcc"] / r["median"]
                row["gpu_vs_omp_best"] = row.get("t_omp_best", float("nan")) / r["median"]
            rows.append(row)

    out = pd.DataFrame(rows)
    out.to_csv(res / f"compare_cuda_{a.tag}.csv", index=False)
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 30)
    print(out.to_string(index=False, float_format=lambda x: f"{x:.4g}"))


if __name__ == "__main__":
    main()
