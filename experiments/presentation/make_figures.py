"""Slide figures for the oral presentation (track A and track C).

Reads only archived results in the repository; no model inference.
Run from the repository root with any Python that has matplotlib:

    python3 experiments/presentation/make_figures.py

Writes PNG (slides), PDF and SVG to experiments/presentation/figures/,
in a white version and a cream version (suffix _cream).
"""

import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.transforms import blended_transform_factory  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "experiments"
OUT = EXP / "presentation" / "figures"

# Reference palette, light surface. Categorical slots 1-3 (validated all-pairs
# for colour-vision deficiency) and an ordinal blue ramp for group size.
SURFACE = "#ffffff"
# Background themes: white, and cream for slides with a cream template.
THEMES = {"": "#ffffff", "_cream": "#faf7f0"}
INK = "#1d1d1b"
INK2 = "#52514e"
MUTED = "#8f8d86"
GRID = "#ecebe6"
CAT = ["#2a78d6", "#eb6834", "#1baf7a"]
SIZE_COLOR = {2: "#86b6ef", 4: "#2a78d6", 8: "#104281"}

available = {f.name for f in font_manager.fontManager.ttflist}
FONT = next((f for f in ("Lato", "Inter", "Noto Sans", "Ubuntu Sans", "DejaVu Sans")
             if f in available), "DejaVu Sans")

plt.rcParams.update(
    {
        "font.family": FONT,
        "font.size": 11,
        "axes.labelcolor": INK2,
        "axes.labelsize": 11,
        "xtick.color": INK2,
        "ytick.color": INK2,
        "xtick.labelsize": 10.5,
        "ytick.labelsize": 10.5,
        "figure.facecolor": SURFACE,
        "axes.facecolor": SURFACE,
        "savefig.facecolor": SURFACE,
        "svg.fonttype": "none",
    }
)


def load(rel):
    return json.loads((EXP / rel).read_text())


def minimal_axes(ax, keep_bottom=False):
    for side in ("top", "right", "left", "bottom"):
        ax.spines[side].set_visible(False)
    if keep_bottom:
        ax.spines["bottom"].set_visible(True)
        ax.spines["bottom"].set_color(GRID)
    ax.tick_params(length=0, pad=6)
    ax.set_axisbelow(True)


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    for ext in ("png", "pdf", "svg"):
        fig.savefig(OUT / f"{name}.{ext}", dpi=240, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


# --------------------------------------------------------------------- A
def track_a_groups():
    e11 = load("measurement_confirmation/results200/analysis.json")["primary"]
    e26 = load("simple_criterion/results/summary.json")["contrasts"]["primary"]
    e27 = load("criterion_budget/results/summary.json")["primary"]
    e28 = load("simple_criterion/components/summary.json")["contrasts"]
    e29 = load("first_token_case/results/summary.json")["contrasts"]
    e32 = load("criterion_depth/results/summary.json")["by_layer"]["3"]["contrasts"]["C-B"]
    e33 = load("vqav2/results/main/summary.json")

    def est(mean, ci):
        return mean, ci[0], ci[1]

    casing = e28["first_case minus teacher_first"]
    sequence = e28["sequence_case_eos minus first_case"]
    # (group, colour, [(dataset, regime, n, (mean, lo, hi), preregistered)])
    # Row -> experiment: E11, E26, E27, E29 | E28, E29 | E28, E29, E32, E33
    return [
        ("Full answer vs first token", CAT[0], [
            ("TextVQA", "layer 0", 200, est(e11["mean_score_difference"] * 100,
                                      [c * 100 for c in e11["ci95"]]), True),
            ("TextVQA", "layer 0", 336, est(e26["difference_pp"], e26["ci95_pp"]), True),
            ("TextVQA", "layer 3 · 72 tokens", 336, est(e27["mean_pp"], e27["ci95_pp"]), True),
            ("TextVQA", "layer 3 · 72 tokens", 384, est(e29["CA"]["mean_pp"], e29["CA"]["ci95_pp"]), False),
        ]),
        ("Casing only", CAT[1], [
            ("TextVQA", "layer 0", 336, est(casing["pp"], casing["ci95_pp"]), False),
            ("TextVQA", "layer 3 · 72 tokens", 384, est(e29["BA"]["mean_pp"], e29["BA"]["ci95_pp"]), True),
        ]),
        ("Sequence only", CAT[2], [
            ("TextVQA", "layer 0", 336, est(sequence["pp"], sequence["ci95_pp"]), False),
            ("TextVQA", "layer 3 · 72 tokens", 384, est(e29["CB"]["mean_pp"], e29["CB"]["ci95_pp"]), False),
            ("TextVQA", "layer 3 · 72 tokens", 400, est(e32["mean_pp"], e32["ci95_pp"]), False),
            ("VQAv2", "layer 3 · 72 tokens", 400, est(e33["difference_pp"], e33["ci95_pp"]), True),
        ]),
    ]


def figure_a(suffix=""):
    groups = track_a_groups()
    fig, ax = plt.subplots(figsize=(7.0, 4.8))
    lab = blended_transform_factory(ax.transAxes, ax.transData)
    col_dataset, col_regime, col_n = -0.62, -0.42, -0.04

    y = 0.0
    for name, color, rows in groups:
        top = y
        ax.text(col_dataset, y, name, transform=lab, ha="left", va="center",
                fontsize=11.5, fontweight="bold", color=color)
        y -= 1
        for dataset, regime, n, (m, lo, hi), prereg in rows:
            ax.plot([lo, hi], [y, y], color=color, lw=3, alpha=0.9,
                    solid_capstyle="round", zorder=2)
            ax.plot(m, y, "o", ms=10, zorder=3, markeredgewidth=2.2,
                    markeredgecolor=color, markerfacecolor=color if prereg else SURFACE)
            ax.text(col_dataset, y, dataset, transform=lab, ha="left", va="center",
                    fontsize=10.5, color=INK2)
            ax.text(col_regime, y, regime, transform=lab, ha="left", va="center",
                    fontsize=10.5, color=INK2)
            ax.text(col_n, y, f"n = {n}", transform=lab, ha="right", va="center",
                    fontsize=10, color=MUTED)
            y -= 1
        ax.axhspan(y + 0.5, top + 0.5, xmin=-0.64, xmax=1.0, color=color,
                   alpha=0.045, lw=0, zorder=0, clip_on=False)
        y -= 0.45

    ax.axvline(0, color=INK2, lw=1.1, zorder=1)
    ax.set_xlim(-3, 10)
    ax.set_ylim(y + 0.4, 0.6)
    ax.set_yticks([])
    ax.set_xticks([-2, 0, 2, 4, 6, 8, 10])
    ax.set_xticklabels(["−2", "0", "+2", "+4", "+6", "+8", "+10"])
    ax.xaxis.grid(True, color=GRID, lw=1)
    ax.set_xlabel("Score gain (pp), 95% CI", labelpad=8)
    minimal_axes(ax)

    legend = [
        Line2D([], [], marker="o", ls="", ms=8.5, markerfacecolor=INK2,
               markeredgecolor=INK2, markeredgewidth=2, label="preregistered"),
        Line2D([], [], marker="o", ls="", ms=8.5, markerfacecolor=SURFACE,
               markeredgecolor=INK2, markeredgewidth=2, label="secondary / post hoc"),
    ]
    ax.legend(handles=legend, loc="lower right", frameon=False, fontsize=10,
              labelcolor=INK2, handletextpad=0.2, borderaxespad=0.2)
    save(fig, "trackA_forest" + suffix)


# --------------------------------------------------------------------- C
def curves():
    path = EXP / "window_interactions/results/curves.csv"
    out = {}
    for r in csv.DictReader(path.open()):
        if r["kind"] == "uniform":
            out.setdefault((int(r["size"]), r["metric"], r["statistic"]), []).append(
                (int(r["layer"]), float(r["mean"]), float(r["lo"]), float(r["hi"])))
    for v in out.values():
        v.sort()
    return out


def figure_c(suffix=""):
    c = curves()
    layers = [p[0] for p in c[(8, "weighted_mass", "excess")]]
    xs = list(range(len(layers)))
    fig, (left, right) = plt.subplots(1, 2, figsize=(9.0, 3.5))

    line = dict(lw=2.4, marker="o", ms=6, markeredgecolor=SURFACE,
                markeredgewidth=1.5, solid_capstyle="round", zorder=3)

    for size in (2, 4, 8):
        pts = c[(size, "weighted_mass", "excess")]
        col = SIZE_COLOR[size]
        left.fill_between(xs, [p[2] * 100 for p in pts], [p[3] * 100 for p in pts],
                          color=col, alpha=0.13, lw=0, zorder=1)
        left.plot(xs, [p[1] * 100 for p in pts], color=col, label=f"{size} windows", **line)
    left.axhline(0, color=INK2, lw=1.1, zorder=2)
    left.text(xs[-1], 0.3, "additive", ha="right", va="bottom", fontsize=10,
              color=MUTED, style="italic")
    k0 = c[(8, "weighted_mass", "excess")][0][1] * 100
    left.text(0.28, k0, f"{k0:.1f}".replace("-", "−"), ha="left", va="center",
              fontsize=10.5, color=SIZE_COLOR[8], fontweight="bold")
    left.set_ylim(-7.2, 1.2)
    left.set_yticks([-6, -4, -2, 0])
    left.set_yticklabels(["−6", "−4", "−2", "0"])
    left.set_title("Group gain minus sum of single windows (pp)", loc="left",
                   fontsize=11.5, color=INK, fontweight="bold", pad=10)

    for size in (2, 4, 8):
        n = [round(p[1] * 200) for p in c[(size, "textvqa_score", "decoded_event")]]
        right.plot(xs, n, color=SIZE_COLOR[size], **line)
        if size == 8:
            for x, v in zip(xs, n):
                right.text(x, v + 0.9, str(v), ha="center", va="bottom",
                           fontsize=10, color=SIZE_COLOR[8], fontweight="bold")
    right.set_ylim(-0.6, 17.5)
    right.set_yticks([0, 5, 10, 15])
    right.set_title("Images with complementarity (of 200)", loc="left",
                    fontsize=11.5, color=INK, fontweight="bold", pad=10)

    for ax in (left, right):
        ax.set_xticks(xs)
        ax.set_xticklabels([str(l) for l in layers])
        ax.set_xlabel("Decoder layer", labelpad=6)
        ax.yaxis.grid(True, color=GRID, lw=1)
        minimal_axes(ax, keep_bottom=True)

    handles, names = left.get_legend_handles_labels()
    fig.legend(handles, names, loc="lower center", bbox_to_anchor=(0.5, -0.07),
               ncol=3, frameon=False, fontsize=10.5, labelcolor=INK2,
               handlelength=1.8, columnspacing=2.2)
    fig.tight_layout(w_pad=3.5)
    save(fig, "trackC_cooperation" + suffix)


def use_surface(color):
    global SURFACE
    SURFACE = color
    plt.rcParams.update({"figure.facecolor": color, "axes.facecolor": color,
                         "savefig.facecolor": color})


if __name__ == "__main__":
    for suffix, color in THEMES.items():
        use_surface(color)
        figure_a(suffix)
        figure_c(suffix)
    print("font:", FONT, "| written to", OUT.relative_to(ROOT))
