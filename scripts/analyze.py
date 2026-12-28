#!/usr/bin/env python3
"""Tong hop CSV thanh median/min/max/IQR/std, tinh speedup & efficiency, ve bieu do.

    python scripts/analyze.py --tag full
Dau ra: results/summary_integrate_<tag>.csv, results/summary_dot_<tag>.csv,
        results/figures_<tag>/*.png
"""
import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from experiment_io import verify_campaign

ROOT = Path(__file__).resolve().parents[1]


def q1(s):
    return s.quantile(0.25)


def q3(s):
    return s.quantile(0.75)


def summarize(df, keys, metric="t_compute_s", extra=()):
    agg = {
        "reps": (metric, "count"),
        "median": (metric, "median"),
        "min": (metric, "min"),
        "max": (metric, "max"),
        "q1": (metric, q1),
        "q3": (metric, q3),
        "std": (metric, "std"),
    }
    for c in extra:
        agg[c + "_median"] = (c, "median")
    out = df.groupby(keys, dropna=False).agg(**agg).reset_index()
    out["iqr"] = out["q3"] - out["q1"]
    return out


# ---------------------------------------------------------------- integrate
def baseline_of(row):
    m = row["method"]
    if m == "simpson_omp":
        return ("simpson_seq", row["func"], row["n"], 0.0, 0)
    if m == "trap_omp":
        return ("trap_seq", row["func"], row["n"], 0.0, 0)
    if m in ("adapt_presplit", "adapt_worklist"):
        return ("adapt_seq", row["func"], 0, row["tol"], row["k"])
    if m == "adapt_task":
        return ("adapt_seq", row["func"], 0, row["tol"], 1)
    return None


def add_speedup(summ, keycols):
    base = {}
    for _, r in summ.iterrows():
        if r["method"].endswith("_seq"):
            base[(r["label"], r["method"], r["func"], r["n"], r["tol"], r["k"])] = r["median"]
    sp, ef = [], []
    for _, r in summ.iterrows():
        b = baseline_of(r)
        t0 = base.get((r["label"],) + b) if b else None
        if t0 is None or not r["median"] > 0:
            sp.append(np.nan)
            ef.append(np.nan)
        else:
            s = t0 / r["median"]
            sp.append(s)
            ef.append(s / r["threads"])
    summ["speedup"] = sp
    summ["efficiency"] = ef
    return summ


def fig_grid(nrows, ncols, w=4.2, h=3.4):
    fig, axes = plt.subplots(nrows, ncols, figsize=(w * ncols, h * nrows), squeeze=False)
    return fig, axes


def plot_speedup(summ, out, family, group_cols, series_col, title, metric="speedup"):
    d = summ[(summ["label"] == "main") & summ["speedup"].notna()]
    d = d[d["method"].isin(family)]
    if d.empty:
        return
    groups = d[group_cols].drop_duplicates().values.tolist()
    ncols = min(4, len(groups))
    nrows = int(np.ceil(len(groups) / ncols))
    fig, axes = fig_grid(nrows, ncols)
    for ax in axes.flat:
        ax.axis("off")
    for ax, g in zip(axes.flat, groups):
        ax.axis("on")
        sub = d
        for c, v in zip(group_cols, g):
            sub = sub[sub[c] == v]
        sub = sub.copy()
        sub["series"] = sub[series_col].astype(str) if isinstance(series_col, str) else \
            sub[series_col].astype(str).agg(" ".join, axis=1)
        for name, s in sub.groupby("series"):
            s = s.sort_values("threads")
            ax.plot(s["threads"], s[metric], marker="o", label=name)
        if metric == "speedup":
            tmax = sub["threads"].max()
            ax.plot([1, tmax], [1, tmax], "k--", lw=0.8, label="ly tuong")
        else:
            ax.axhline(1.0, color="k", ls="--", lw=0.8)
        ax.set_title(", ".join(f"{c}={v}" for c, v in zip(group_cols, g)), fontsize=9)
        ax.set_xlabel("so luong")
        ax.set_ylabel(metric)
        ax.grid(alpha=0.3)
    handles, labels = [], []
    for ax in axes.flat:
        h, l = ax.get_legend_handles_labels()
        for hh, ll in zip(h, l):
            if ll not in labels:
                handles.append(hh)
                labels.append(ll)
    fig.legend(handles, labels, loc="lower center", ncol=min(6, len(labels)), fontsize=8)
    fig.suptitle(title)
    fig.tight_layout(rect=(0, 0.06, 1, 0.96))
    fig.savefig(out, dpi=130)
    plt.close(fig)


def analyze_integrate(path, figdir, tag, outdir):
    df = pd.read_csv(path)
    keys = ["label", "method", "func", "n", "tol", "k", "threads", "sched", "chunk", "cutoff"]
    summ = summarize(df, keys, extra=("t_init_s", "t_total_s", "abs_err", "rel_err", "evals", "imbalance"))
    summ = add_speedup(summ, keys)
    summ.to_csv(outdir / f"summary_integrate_{tag}.csv", index=False)

    main = summ[summ["label"] == "main"].copy()
    main["series"] = main["method"] + np.where(main["sched"] != "-", "/" + main["sched"], "")
    # speedup / efficiency
    up = main[main["method"] == "simpson_omp"]
    ad = main[main["method"].isin(["adapt_presplit", "adapt_worklist", "adapt_task"])]
    for metric in ("speedup", "efficiency"):
        plot_speedup(pd.concat([up, ad]).assign(label="main"), figdir / f"{metric}_uniform.png",
                     ["simpson_omp"], ["func", "n"], "series", f"Chia deu (Simpson): {metric}", metric)
        plot_speedup(pd.concat([up, ad]).assign(label="main"), figdir / f"{metric}_adaptive.png",
                     ["adapt_presplit", "adapt_worklist", "adapt_task"], ["func", "tol"], "series",
                     f"Thich nghi: {metric}", metric)
    # mat can bang tai (cach A)
    im = main[(main["method"] == "adapt_presplit") & main["imbalance_median"].notna()]
    if not im.empty:
        groups = im[["func", "tol"]].drop_duplicates().values.tolist()
        ncols = min(4, len(groups))
        nrows = int(np.ceil(len(groups) / ncols))
        fig, axes = fig_grid(nrows, ncols)
        for ax in axes.flat:
            ax.axis("off")
        for ax, (f, t) in zip(axes.flat, groups):
            ax.axis("on")
            s = im[(im["func"] == f) & (im["tol"] == t)]
            for sc, ss in s.groupby("sched"):
                ss = ss.sort_values("threads")
                ax.plot(ss["threads"], ss["imbalance_median"], marker="o", label=sc)
            ax.axhline(1.0, color="k", ls="--", lw=0.8)
            ax.set_title(f"{f}, tol={t:g}", fontsize=9)
            ax.set_xlabel("so luong"); ax.set_ylabel("max/mean thoi gian ban"); ax.grid(alpha=0.3)
            ax.legend(fontsize=8)
        fig.suptitle("Cach A (chia truoc): mat can bang tai")
        fig.tight_layout(rect=(0, 0, 1, 0.96))
        fig.savefig(figdir / "imbalance_presplit.png", dpi=130)
        plt.close(fig)
    # nghien cuu K
    sk = summ[summ["label"] == "study_k"]
    if not sk.empty:
        fig, axes = fig_grid(1, sk["func"].nunique())
        for ax, (f, s) in zip(axes.flat, sk.groupby("func")):
            for (m, sc), ss in s.groupby(["method", "sched"]):
                ss = ss.sort_values("k")
                ax.plot(ss["k"], ss["median"], marker="o", label=f"{m}/{sc}" if sc != "-" else m)
            ax.set_xscale("log", base=2); ax.set_yscale("log")
            ax.set_title(f"{f}, tol=1e-9, 8 luong"); ax.set_xlabel("K (so doan chia truoc)")
            ax.set_ylabel("thoi gian (s)"); ax.grid(alpha=0.3); ax.legend(fontsize=7)
        fig.tight_layout(); fig.savefig(figdir / "study_k.png", dpi=130); plt.close(fig)
    sc_ = summ[summ["label"] == "study_cutoff"]
    if not sc_.empty:
        fig, axes = fig_grid(1, sc_["func"].nunique())
        for ax, (f, s) in zip(axes.flat, sc_.groupby("func")):
            s = s.sort_values("cutoff")
            ax.plot(s["cutoff"], s["median"], marker="o")
            ax.set_yscale("log"); ax.set_title(f"task, {f}, tol=1e-9, 8 luong")
            ax.set_xlabel("cutoff (do sau tao task)"); ax.set_ylabel("thoi gian (s)"); ax.grid(alpha=0.3)
        fig.tight_layout(); fig.savefig(figdir / "study_cutoff.png", dpi=130); plt.close(fig)
    # sai so theo so lan goi ham
    ac = summ[summ["label"] == "accuracy"]
    if not ac.empty:
        fig, axes = fig_grid(1, ac["func"].nunique())
        for ax, (f, s) in zip(axes.flat, ac.groupby("func")):
            for m, ss in s.groupby("method"):
                ss = ss.sort_values("evals_median")
                ax.plot(ss["evals_median"], ss["abs_err_median"].clip(lower=1e-17), marker="o", label=m)
            ax.set_xscale("log"); ax.set_yscale("log")
            ax.set_title(f); ax.set_xlabel("so lan goi ham"); ax.set_ylabel("sai so tuyet doi")
            ax.grid(alpha=0.3); ax.legend(fontsize=8)
        fig.suptitle("Chia deu vs thich nghi: sai so theo chi phi")
        fig.tight_layout(rect=(0, 0, 1, 0.95)); fig.savefig(figdir / "accuracy.png", dpi=130); plt.close(fig)
    return summ


# --------------------------------------------------------------------- dot
def analyze_dot(path, figdir, tag, outdir):
    df = pd.read_csv(path)
    keys = ["label", "mode", "data", "n", "threads"]
    summ = summarize(df, keys, extra=("t_init_s", "t_total_s", "rel_err"))
    base = {(r.label, r.n, r.data): r["median"] for _, r in summ.iterrows() if r["mode"] == "seq"}
    sp, ef = [], []
    for _, r in summ.iterrows():
        t0 = base.get((r["label"], r["n"], r["data"]))
        if t0 is None or r["mode"] == "seq":
            sp.append(np.nan); ef.append(np.nan)
        else:
            sp.append(t0 / r["median"]); ef.append(t0 / r["median"] / r["threads"])
    summ["speedup"] = sp
    summ["efficiency"] = ef
    summ.to_csv(outdir / f"summary_dot_{tag}.csv", index=False)
    main = summ[(summ["label"] == "main") & summ["speedup"].notna()]
    if not main.empty:
        ns = sorted(main["n"].unique())
        fig, axes = fig_grid(1, len(ns))
        for ax, n in zip(axes.flat, ns):
            for m, s in main[main["n"] == n].groupby("mode"):
                s = s.sort_values("threads")
                ax.plot(s["threads"], s["speedup"], marker="o", label=m)
            tmax = main["threads"].max()
            ax.plot([1, tmax], [1, tmax], "k--", lw=0.8, label="ly tuong")
            ax.set_title(f"n={int(n):,}"); ax.set_xlabel("so luong"); ax.set_ylabel("speedup")
            ax.grid(alpha=0.3); ax.legend(fontsize=8)
        fig.suptitle("Tich vo huong: speedup (thoi gian tinh toan)")
        fig.tight_layout(rect=(0, 0, 1, 0.95)); fig.savefig(figdir / "dot_speedup.png", dpi=130); plt.close(fig)
    nv = summ[summ["label"] == "naive"]
    if not nv.empty:
        fig, ax = plt.subplots(figsize=(7, 4))
        for (m, n), s in nv.groupby(["mode", "n"]):
            s = s.sort_values("threads")
            ax.plot(s["threads"], s["median"], marker="o", label=f"{m} n={int(n):,}")
        ax.set_yscale("log"); ax.set_xlabel("so luong"); ax.set_ylabel("thoi gian (s)")
        ax.set_title("atomic/critical tung phan tu (de so sanh)"); ax.grid(alpha=0.3); ax.legend(fontsize=7)
        fig.tight_layout(); fig.savefig(figdir / "dot_naive.png", dpi=130); plt.close(fig)
    return summ


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="smoke")
    args = ap.parse_args()
    res = ROOT / "results"
    try:
        verify_campaign(res, args.tag)
    except (OSError, ValueError, KeyError) as exc:
        raise SystemExit(f"Khong phan tich: {exc}") from None
    figdir = res / f"figures_{args.tag}"
    figdir.mkdir(exist_ok=True)
    pi = res / f"raw_integrate_{args.tag}.csv"
    pd_ = res / f"raw_dot_{args.tag}.csv"
    if pi.exists():
        analyze_integrate(pi, figdir, args.tag, res)
        print("Da tao summary_integrate va bieu do trong", figdir)
    if pd_.exists():
        analyze_dot(pd_, figdir, args.tag, res)
        print("Da tao summary_dot va bieu do trong", figdir)
    if not pi.exists() and not pd_.exists():
        raise SystemExit(f"Khong thay du lieu cho tag '{args.tag}' trong {res}")


if __name__ == "__main__":
    main()
