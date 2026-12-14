#!/usr/bin/env python3
"""Sinh các biểu đồ gọn, cỡ chữ lớn dành riêng cho slide thuyết trình từ CSV kết quả."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
OUT = ROOT / "slides" / "images"
OUT.mkdir(parents=True, exist_ok=True)

HUST_BLUE = "#005a8c"
HUST_RED = "#ce1628"
PALETTE = {
    "f1": "#005a8c",
    "f2": "#e67e22",
    "f3": "#ce1628",
    "f4": "#2e8b57",
}

plt.rcParams.update({
    "font.size": 11,
    "axes.titlesize": 12,
    "axes.labelsize": 11,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "legend.fontsize": 9.5,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})


def make_dot_figs(sd: pd.DataFrame) -> None:
    # 1. slide_dot_speedup.png: N=1e8 omp_reduction & omp_local_critical
    d8 = sd[(sd["label"] == "main") & (sd["n"] == 100_000_000) & (sd["speedup"].notna())]
    fig, ax = plt.subplots(figsize=(5.6, 4.0))
    for mode, lbl, col, mk in [
        ("omp_reduction", "omp_reduction", HUST_BLUE, "o"),
        ("omp_local_critical", "omp_local_critical", "#e67e22", "s"),
    ]:
        s = d8[d8["mode"] == mode].sort_values("threads")
        ax.plot(s["threads"], s["speedup"], marker=mk, lw=2.2, ms=6.5, color=col, label=lbl)
    ax.axhline(2.0, color=HUST_RED, ls="--", lw=1.3, label="~2x (băng thông RAM)")
    ax.set_xticks([1, 2, 4, 6, 8, 12])
    ax.set_ylim(0, 2.55)
    ax.set_xlabel("Số luồng (p)")
    ax.set_ylabel("Speedup ($T_s / T_p$)")
    ax.set_title("Tích vô hướng $N=10^8$: bão hòa quanh 2x")
    ax.grid(alpha=0.3)
    ax.legend(loc="lower right", frameon=True)
    fig.tight_layout()
    fig.savefig(OUT / "slide_dot_speedup.png", dpi=200)
    plt.close(fig)

    # 2. slide_dot_naive.png: N=1e7 atomic & critical vs seq
    d7 = sd[(sd["label"] == "naive") & (sd["n"] == 10_000_000)]
    seq_ms = float(d7[d7["mode"] == "seq"]["median"].iloc[0]) * 1000.0
    fig, ax = plt.subplots(figsize=(5.6, 4.0))
    for mode, lbl, col, mk in [
        ("omp_atomic", "omp_atomic", HUST_BLUE, "o"),
        ("omp_critical", "omp_critical", HUST_RED, "^"),
    ]:
        s = d7[d7["mode"] == mode].sort_values("threads")
        ax.plot(s["threads"], s["median"] * 1000.0, marker=mk, lw=2.2, ms=6.5, color=col, label=lbl)
    ax.axhline(seq_ms, color="#2e8b57", ls="--", lw=1.5, label=f"Tuần tự ({seq_ms:.1f} ms)")
    ax.set_yscale("log")
    ax.set_xticks([1, 2, 4, 8])
    ax.set_xlabel("Số luồng (p)")
    ax.set_ylabel("Thời gian tính (ms, thang log)")
    ax.set_title("Tranh chấp khóa $N=10^7$: càng nhiều luồng càng chậm")
    ax.grid(alpha=0.3, which="both")
    ax.legend(loc="center right", frameon=True)
    fig.tight_layout()
    fig.savefig(OUT / "slide_dot_naive.png", dpi=200)
    plt.close(fig)


def make_uniform_fig(si: pd.DataFrame) -> None:
    # 3. slide_uniform_n1e8.png: 1x2 Speedup & Efficiency at N=1e8
    u8 = si[(si["label"] == "main") & (si["method"] == "simpson_omp") & (si["n"] == 100_000_000)]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.0, 4.3))
    labels = {
        "f1": "$f_1$: $x^2 e^{-x}$ (nặng)",
        "f2": "$f_2$: đỉnh nhọn (nhẹ)",
        "f3": "$f_3$: dao động (nặng)",
        "f4": "$f_4$: $\\sqrt{x}$ (nhẹ)",
    }
    for f in ["f1", "f2", "f3", "f4"]:
        s = u8[u8["func"] == f].sort_values("threads")
        ax1.plot(s["threads"], s["speedup"], marker="o", lw=2.2, ms=6, color=PALETTE[f], label=labels[f])
        ax2.plot(s["threads"], s["efficiency"], marker="o", lw=2.2, ms=6, color=PALETTE[f], label=labels[f])

    ax1.plot([1, 12], [1, 12], "k--", lw=1.1, label="Lý tưởng ($S_p = p$)")
    for ax in (ax1, ax2):
        ax.axvline(4, color="gray", ls=":", lw=1.1)
        ax.axvline(8, color="gray", ls=":", lw=1.1)
        ax.set_xticks([1, 2, 4, 6, 8, 12])
        ax.set_xlabel("Số luồng (p)")
        ax.grid(alpha=0.3)

    ax1.text(4.15, 10.6, "4 P-core", fontsize=8.5, color="dimgray")
    ax1.text(8.15, 10.6, "+HT | +4 E-core", fontsize=8.5, color="dimgray")
    ax1.set_ylabel("Speedup ($T_s / T_p$)")
    ax1.set_title("Độ tăng tốc ($N=10^8$, static)")
    ax1.legend(loc="upper left", fontsize=8.5, frameon=True)

    ax2.axhline(1.0, color="k", ls="--", lw=1.1, label="Lý tưởng ($E_p = 1$)")
    ax2.set_ylim(0, 1.12)
    ax2.set_ylabel("Efficiency ($E_p = S_p / p$)")
    ax2.set_title("Hiệu suất sử dụng luồng ($N=10^8$)")
    ax2.legend(loc="upper right", fontsize=8.5, frameon=True)

    fig.tight_layout()
    fig.savefig(OUT / "slide_uniform_n1e8.png", dpi=200)
    plt.close(fig)


def make_adaptive_figs(si: pd.DataFrame, sk1: pd.DataFrame) -> None:
    # 4. slide_imbalance_f3.png: Cách A on f3, tol=1e-12, K=1024
    im = si[(si["label"] == "main") & (si["method"] == "adapt_presplit") &
            (si["func"] == "f3") & (si["tol"] == 1e-12)]
    fig, ax = plt.subplots(figsize=(5.6, 3.9))
    for sc, lbl, col, mk in [
        ("static", "schedule(static)", HUST_RED, "s"),
        ("dynamic", "schedule(dynamic)", HUST_BLUE, "o"),
    ]:
        s = im[im["sched"] == sc].sort_values("threads")
        ax.plot(s["threads"], s["imbalance_median"], marker=mk, lw=2.2, ms=6.5, color=col, label=lbl)
        last = s.iloc[-1]
        ax.annotate(f"{last['imbalance_median']:.2f}",
                    xy=(last["threads"], last["imbalance_median"]),
                    xytext=(-26, 6 if sc == "static" else -14),
                    textcoords="offset points", fontsize=9.5, fontweight="bold", color=col)
    ax.axhline(1.0, color="#2e8b57", ls="--", lw=1.4, label="Cân bằng hoàn hảo (1.0)")
    ax.set_xticks([1, 2, 4, 6, 8, 12])
    ax.set_ylim(0, 13.5)
    ax.set_xlabel("Số luồng (p)")
    ax.set_ylabel("Imbalance ($\\max\\,\\text{busy}_t / \\overline{\\text{busy}}$)")
    ax.set_title("Cách A ($f_3$, $\\mathrm{tol}=10^{-12}$, $K=1024$)")
    ax.grid(alpha=0.3)
    ax.legend(loc="upper left", frameon=True)
    fig.tight_layout()
    fig.savefig(OUT / "slide_imbalance_f3.png", dpi=200)
    plt.close(fig)

    # 5. slide_adaptive_f3.png: 1x2 Time (log) & Speedup on f3 tol=1e-12
    a3 = si[(si["label"] == "main") & (si["func"] == "f3") & (si["tol"] == 1e-12)]
    k1_3 = sk1[(sk1["func"] == "f3") & (sk1["tol"] == 1e-12)]

    series = [
        ("C: worklist, K=1*", k1_3[k1_3["method"] == "adapt_worklist"], "#2e8b57", "o", "-"),
        ("B: task, K=1 (cutoff 12)", a3[a3["method"] == "adapt_task"], "#8e44ad", "D", "-"),
        ("C: worklist, K=1024", a3[a3["method"] == "adapt_worklist"], HUST_BLUE, "^", "--"),
        ("A: chia trước K=1024 (dynamic)", a3[(a3["method"] == "adapt_presplit") & (a3["sched"] == "dynamic")], "#e67e22", "s", "--"),
        ("A: chia trước K=1024 (static)", a3[(a3["method"] == "adapt_presplit") & (a3["sched"] == "static")], HUST_RED, "x", ":"),
    ]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.0, 4.3))
    for lbl, df_s, col, mk, ls in series:
        s = df_s.sort_values("threads")
        ax1.plot(s["threads"], s["median"], marker=mk, ls=ls, lw=2.1, ms=6, color=col, label=lbl)
        ax2.plot(s["threads"], s["speedup"], marker=mk, ls=ls, lw=2.1, ms=6, color=col, label=lbl)

    ax1.set_yscale("log")
    ax1.set_xticks([1, 2, 4, 6, 8, 12])
    ax1.set_xlabel("Số luồng (p)")
    ax1.set_ylabel("Thời gian tính (s, thang log)")
    ax1.set_title("Thời gian thực thi ($f_3$, $\\mathrm{tol}=10^{-12}$)")
    ax1.grid(alpha=0.3, which="both")
    ax1.legend(loc="center left", bbox_to_anchor=(0.01, 0.50), fontsize=8.3, frameon=True)

    ax2.axhline(1.0, color="gray", ls=":", lw=1.1)
    ax2.set_xticks([1, 2, 4, 6, 8, 12])
    ax2.set_ylim(0.4, 2.4)
    ax2.set_xlabel("Số luồng (p)")
    ax2.set_ylabel("Speedup (so với chuẩn từng cây)")
    ax2.set_title("Độ tăng tốc tương đối ($f_3$, $\\mathrm{tol}=10^{-12}$)")
    ax2.grid(alpha=0.3)
    ax2.legend(loc="upper left", fontsize=8.3, frameon=True)

    fig.tight_layout()
    fig.savefig(OUT / "slide_adaptive_f3.png", dpi=200)
    plt.close(fig)

    # 6. slide_study_k.png: f3 tol=1e-9, 8 threads
    sk = si[(si["label"] == "study_k") & (si["func"] == "f3") & (si["method"] == "adapt_presplit")]
    fig, ax = plt.subplots(figsize=(5.4, 3.8))
    for sc, lbl, col, mk in [
        ("dynamic", "schedule(dynamic)", HUST_BLUE, "o"),
        ("static", "schedule(static)", HUST_RED, "s"),
    ]:
        s = sk[sk["sched"] == sc].sort_values("k")
        ax.plot(s["k"], s["median"] * 1000.0, marker=mk, lw=2.1, ms=6, color=col, label=lbl)
    ax.set_xscale("log", base=2)
    ax.set_xlabel("Số đoạn chia trước $K$")
    ax.set_ylabel("Thời gian tính (ms)")
    ax.set_title("Nghiên cứu $K$ (Cách A, $f_3$, $\\mathrm{tol}=10^{-9}$, 8t)")
    ax.grid(alpha=0.3)
    ax.legend(frameon=True)
    fig.tight_layout()
    fig.savefig(OUT / "slide_study_k.png", dpi=200)
    plt.close(fig)

    # 7. slide_study_cutoff.png: f3 tol=1e-9, 8 threads
    sc_ = si[(si["label"] == "study_cutoff") & (si["func"] == "f3")].sort_values("cutoff")
    seq_f3_ms = float(si[(si["label"] == "main") & (si["func"] == "f3") &
                         (si["method"] == "adapt_seq") & (si["tol"] == 1e-9) & (si["k"] == 1)]["median"].iloc[0]) * 1000.0
    fig, ax = plt.subplots(figsize=(5.4, 3.8))
    ax.plot(sc_["cutoff"], sc_["median"] * 1000.0, marker="o", lw=2.1, ms=6, color=HUST_BLUE, label="Cách B (omp task)")
    ax.axhline(seq_f3_ms, color="#2e8b57", ls="--", lw=1.4, label=f"Tuần tự $K=1$ ({seq_f3_ms:.2f} ms)")
    ax.set_xlabel("Ngưỡng cutoff (độ sâu tạo task)")
    ax.set_ylabel("Thời gian tính (ms)")
    ax.set_title("Nghiên cứu cutoff (Cách B, $f_3$, $\\mathrm{tol}=10^{-9}$, 8t)")
    ax.grid(alpha=0.3)
    ax.legend(frameon=True)
    fig.tight_layout()
    fig.savefig(OUT / "slide_study_cutoff.png", dpi=200)
    plt.close(fig)


def main() -> None:
    si = pd.read_csv(RES / "summary_integrate_pinned2.csv")
    sk1 = pd.read_csv(RES / "summary_integrate_k1.csv")
    sd = pd.read_csv(RES / "summary_dot_pinned2.csv")
    make_dot_figs(sd)
    make_uniform_fig(si)
    make_adaptive_figs(si, sk1)
    print("Generated 7 clean slide figures in", OUT)


if __name__ == "__main__":
    main()
