"""Figures for the paper, drawn at 12 in width with fonts of at least 14 pt."""

from __future__ import annotations

import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

INK = "#1f2933"
PALETTE = ["#1b6f8a", "#c2571a", "#5b8c2a", "#7a4ea3"]

plt.rcParams.update({
    "font.size": 15,
    "axes.titlesize": 16,
    "axes.labelsize": 15,
    "xtick.labelsize": 14,
    "ytick.labelsize": 14,
    "legend.fontsize": 13.5,
    "axes.edgecolor": INK,
    "axes.labelcolor": INK,
    "xtick.color": INK,
    "ytick.color": INK,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "pdf.fonttype": 42,
    "svg.hashsalt": "bounded-influence",
})


def signal_figure(sig: dict, path: pathlib.Path):
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 5.0), constrained_layout=True)
    n = sig["_dense"]["n"]
    labels = {"0": "independent", "1e-05": r"$\rho=10^{-5}$", "0.0001": r"$\rho=10^{-4}$", "0.001": r"$\rho=10^{-3}$"}
    for (key, acc), col in zip(sig["_dense"]["acc"].items(), PALETTE):
        a.plot(n, [100 * x for x in acc], color=col, lw=2.4, label=labels.get(key, key))
    a.set_xscale("log")
    a.set_ylim(48, 101)
    a.set_xlabel("readings $n$")
    a.set_ylabel("best accuracy (%)")
    a.set_title("(a) accuracy against readings, $a/\\sigma=0.01$", loc="left")
    a.legend(frameon=False, loc="upper left")
    a.grid(alpha=0.25)

    rhos = [1e-7, 1e-6, 1e-5, 3e-5, 1e-4, 1e-3]
    from bounded.signal import samples_needed_equicorrelated

    for t, col in zip([0.75, 0.9, 0.99], PALETTE):
        xs, ys = [], []
        import numpy as np

        for r in np.logspace(-7, -3, 200):
            v = samples_needed_equicorrelated(sig["snr"], t, float(r))
            if v is None:
                break
            xs.append(r)
            ys.append(v)
        b.plot(xs, ys, color=col, lw=2.4, label=f"target {int(round(100 * t))}%")
        b.axvline(sig["critical_correlation"][f"{t:g}"], color=col, ls=":", lw=1.6)
    b.set_xscale("log")
    b.set_yscale("log")
    b.set_xlabel(r"noise correlation $\rho$ between readings")
    b.set_ylabel("readings needed")
    b.set_title("(b) cost of a target accuracy", loc="left")
    b.legend(frameon=False, loc="upper left")
    b.grid(alpha=0.25)
    del rhos
    fig.savefig(path, metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


def composition_figure(comp: dict, views: dict, path: pathlib.Path):
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 5.0), constrained_layout=True)
    six = comp["six_workers"]["counts"]
    js = [int(j) for j in six if int(j) <= 6]
    frac6 = [100 * six[str(j)]["full"] / six[str(j)]["total"] for j in js]
    eight = comp["eight_workers"]["counts"]
    js8 = [1, 2, 3]
    frac8 = [100 * eight[str(j)]["full"] / eight[str(j)]["total"] for j in js8]
    frac8.append(100 * comp["eight_workers"]["count_four"]["full"] / comp["eight_workers"]["count_four"]["total"])
    js8.append(4)
    w = 0.38
    a.bar([j - w / 2 for j in js], frac6, width=w, color=PALETTE[0], label="six machines, two occupied")
    a.bar([j + w / 2 for j in js8], frac8, width=w, color=PALETTE[1], label="eight machines, three occupied")
    a.set_xticks(js)
    a.set_xlabel("number of balanced count reports combined")
    a.set_ylabel("families allowing full service (%)")
    a.set_title("(a) zero-disclosure feasibility", loc="left")
    a.set_ylim(0, 112)
    a.legend(frameon=False, loc="upper right")
    a.grid(axis="y", alpha=0.25)

    names = {
        "exact": "exact machine identities",
        "three_pairs": "counts in three pairs",
        "composed_3": "three combined split counts",
        "two_triples": "counts in two triples",
    }
    styles = {"exact": "-", "three_pairs": "--", "composed_3": ":", "two_triples": "-"}
    for (key, label), col in zip(names.items(), PALETTE):
        series = views[key]
        xs = [float(x) for x in series]
        ys = [100 * series[x] for x in series]
        b.plot(xs, ys, styles[key], color=col, lw=2.6, marker="o", ms=5, label=label)
    b.set_xlabel(r"permitted distance $\delta$ (total variation)")
    b.set_ylabel("guaranteed success (%)")
    b.set_title("(b) linear-program optimum, $m=6$, $k=d=2$", loc="left")
    b.set_ylim(-4, 108)
    b.legend(frameon=False, loc="lower right")
    b.grid(alpha=0.25)
    fig.savefig(path, metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)
