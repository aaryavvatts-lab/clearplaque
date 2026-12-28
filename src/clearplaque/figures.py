"""Static figures for the project READMEs, drawn from results/*.json."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

from clearplaque.export import RESULTS  # noqa: E402
from clearplaque.fetch import ROOT  # noqa: E402
from clearplaque.panel import ANCHOR, GROUP_LABELS, PANEL  # noqa: E402

FIGURES = ROOT / "figures"
COLOR = {"lab": "#257de0", "brain": "#f47230", "seeded": "#00b894"}
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"

plt.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.sans-serif": ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"],
        "font.size": 10,
        "text.color": INK,
        "axes.edgecolor": AXIS,
        "axes.labelcolor": INK2,
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "xtick.color": INK2,
        "ytick.color": INK2,
        "axes.grid": True,
        "axes.axisbelow": True,
        "grid.color": GRID,
        "grid.linewidth": 0.8,
        "savefig.dpi": 200,
        "savefig.bbox": "tight",
        "figure.facecolor": "white",
    }
)


def _load() -> dict[str, dict]:
    return {e.pdb_id: json.loads((RESULTS / f"{e.pdb_id}.json").read_text()) for e in PANEL}


def _label(e) -> str:
    return f"{e.pdb_id}  {e.nickname}"


def _group_legend(ax, loc="lower right"):
    handles = [Line2D([], [], color=COLOR[g], lw=6, label=GROUP_LABELS[g]) for g in COLOR]
    ax.legend(handles=handles, loc=loc, frameon=False, fontsize=9, labelcolor=INK2)


def meet_figure(res, out: Path):
    fig, ax = plt.subplots(figsize=(8, 4.6))
    for y, e in enumerate(reversed(PANEL)):
        m = res[e.pdb_id]["meet"]
        ax.plot([1, e.length], [y, y], color=GRID, lw=6, solid_capstyle="round", zorder=1)
        ax.plot(
            [m["first_residue"], m["last_residue"]],
            [y, y],
            color=COLOR[e.group],
            lw=6,
            solid_capstyle="round",
            zorder=2,
            alpha=0.35,
        )
        ax.plot(
            [m["well_defined_first"], m["well_defined_last"]],
            [y, y],
            color=COLOR[e.group],
            lw=6,
            solid_capstyle="round",
            zorder=3,
        )
        ax.text(
            e.length + 1.2, y, f"{m['molecules']} molecules", va="center", fontsize=8, color=INK2
        )
    ax.set_yticks(range(len(PANEL)), [_label(e) for e in reversed(PANEL)])
    ax.set_xlim(0, 50)
    ax.set_xticks([1, 10, 20, 30, 42])
    ax.set_xlabel(
        "residue number (Aβ is 40 or 42 residues long). Pale: in the model; "
        "solid: placed the same way in every model"
    )
    ax.grid(axis="y", visible=False)
    ax.set_title("Which part of the peptide is built into each fibril")
    _group_legend(ax, loc="upper left")
    ax.legend_.set_bbox_to_anchor((0, -0.18))
    fig.savefig(out)
    plt.close(fig)


def ladder_figure(res, out: Path):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4.2), gridspec_kw={"width_ratios": [1.1, 1]})
    prof = res[ANCHOR]["ladder"]["profile"]
    xs = [int(k) for k in prof]
    a1.axhspan(4.7, 4.9, color=GRID, zorder=0)
    a1.plot(xs, list(prof.values()), color=COLOR["lab"], lw=2, marker="o", ms=4)
    a1.set_ylim(4.0, 5.4)
    a1.set_xlabel("residue")
    a1.set_ylabel("distance to the same residue one layer up (Å)")
    a1.set_title("2BEG: every residue sits about 4.7 Å above its twin")
    names = [e.pdb_id for e in PANEL]
    for i, e in enumerate(PANEL):
        lad = res[e.pdb_id]["ladder"]
        meds = [m["median"] for m in lad["per_model"]]
        if len(meds) > 1:  # spread of the per-model medians
            a2.plot([min(meds), max(meds)], [i, i], color=AXIS, lw=3, solid_capstyle="round")
        a2.plot(
            lad["ensemble"]["pooled"]["median"],
            i,
            "o",
            color=COLOR[e.group],
            ms=8,
            markeredgecolor="white",
            markeredgewidth=1.5,
        )
    a2.axvspan(4.7, 4.9, color=GRID, zorder=0)
    a2.set_yticks(range(len(names)), names)
    a2.invert_yaxis()
    a2.set_xlim(4.5, 5.4)
    a2.set_xlabel("layer spacing (Å): dot = all models, bar = model-to-model range")
    a2.set_title("All eleven fibrils")
    a2.grid(axis="y", visible=False)
    fig.tight_layout()
    handles = [Line2D([], [], color=COLOR[g], lw=6, label=GROUP_LABELS[g]) for g in COLOR]
    fig.legend(
        handles=handles,
        loc="lower center",
        ncol=3,
        frameon=False,
        fontsize=9,
        labelcolor=INK2,
        bbox_to_anchor=(0.5, -0.06),
    )
    fig.savefig(out)
    plt.close(fig)


def clasp_figure(res, out: Path):
    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    for y, e in enumerate(reversed(PANEL)):
        dk = res[e.pdb_id]["clasp"]["d23_k28"]
        b = dk["between_layers"] if dk else {"best_share": 0.0, "best_step": None}
        ax.barh(y, b["best_share"], color=COLOR[e.group], height=0.6)
        if b["best_step"] and b["best_step"] > 1:
            ax.text(
                b["best_share"] - 0.02,
                y,
                f"{b['best_step']} layers apart",
                va="center",
                ha="right",
                fontsize=7.5,
                color="white",
            )
        top = res[e.pdb_id]["clasp"]["bridge_types"]
        note = f"{top[0]['kind']} ({top[0]['relation']})" if top else "no salt bridges"
        ax.text(
            1.03, y, note, va="center", fontsize=8, color=INK2, transform=ax.get_yaxis_transform()
        )
    ax.set_yticks(range(len(PANEL)), [_label(e) for e in reversed(PANEL)])
    ax.set_xlim(0, 1)
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.set_xlabel("share of layer pairs joined by a D23–K28 clasp (≤ 4 Å)")
    ax.set_title("No fibril from a patient's brain uses the D23–K28 clasp between layers")
    ax.text(
        1.03,
        len(PANEL) - 0.2,
        "most common salt bridge",
        fontsize=8,
        color=INK,
        weight="bold",
        transform=ax.get_yaxis_transform(),
    )
    ax.grid(axis="y", visible=False)
    fig.savefig(out)
    plt.close(fig)


def shape_figure(res, out: Path):
    pts = [
        q for e in PANEL for layer in res[e.pdb_id]["shape"]["cross_section"] for q in layer["xy"]
    ]
    reach = max(max(abs(x), abs(y)) for x, y in pts) + 4  # one scale for every panel
    fig, axes = plt.subplots(3, 4, figsize=(11, 8.4))
    for ax, e in zip(axes.flat, PANEL, strict=False):
        for layer in res[e.pdb_id]["shape"]["cross_section"]:
            xs, ys = zip(*layer["xy"], strict=True)
            ax.plot(xs, ys, color=COLOR[e.group], lw=2, solid_capstyle="round")
            ax.plot(xs[0], ys[0], "o", color=COLOR[e.group], ms=4)
        ax.set_aspect("equal")
        ax.set_xlim(-reach, reach)
        ax.set_ylim(-reach, reach)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.grid(False)
        for s in ax.spines.values():
            s.set_visible(False)
        ax.set_title(f"{e.pdb_id}\n{e.nickname}", fontsize=9, loc="center")
    last = axes.flat[-1]
    last.axis("off")
    _group_legend(last, loc="center")
    fig.suptitle(
        "Each fibril seen straight down its long axis (one layer, dot = first residue)",
        x=0.02,
        ha="left",
        fontsize=12,
        weight="bold",
    )
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)


def ramachandran_figure(res, out: Path):
    fig, ax = plt.subplots(figsize=(5, 5))
    ax.add_patch(plt.Rectangle((-180, 90), 135, 90, color="#cce3fd", zorder=0))
    ax.add_patch(plt.Rectangle((-180, -180), 135, 30, color="#cce3fd", zorder=0))
    sh = res[ANCHOR]["shape"]
    pts = sh["ramachandran_model_1"]
    mid = [p for p in pts if p["chain"] == sh["middle_chain"]]
    rest = [p for p in pts if p["chain"] != sh["middle_chain"]]
    ax.scatter(
        [p["phi"] for p in rest],
        [p["psi"] for p in rest],
        s=12,
        color=AXIS,
        edgecolor="white",
        linewidth=0.5,
        label="other four molecules",
    )
    ax.scatter(
        [p["phi"] for p in mid],
        [p["psi"] for p in mid],
        s=26,
        color=COLOR["lab"],
        edgecolor="white",
        linewidth=0.8,
        label=f"middle molecule (chain {sh['middle_chain']})",
    )
    ax.legend(loc="lower right", frameon=False, fontsize=8, labelcolor=INK2)
    ax.set_xlim(-180, 180)
    ax.set_ylim(-180, 180)
    ax.set_xticks(range(-180, 181, 90))
    ax.set_yticks(range(-180, 181, 90))
    ax.set_xlabel("φ (degrees)")
    ax.set_ylabel("ψ (degrees)")
    ax.set_title(
        f"2BEG middle molecule: {sh['middle_chain_beta']} of "
        f"{sh['middle_chain_angles']} in the β region"
    )
    fig.savefig(out)
    plt.close(fig)


def control_figure(res, out: Path):
    fig, ax = plt.subplots(figsize=(8, 4.6))
    for e in PANEL:
        p = res[e.pdb_id]["control"]["model_1"]["profile"]
        ks = sorted(int(k) for k in p)
        ax.plot(
            ks,
            [p[str(k)]["median"] for k in ks],
            color=COLOR[e.group],
            lw=2.6 if e.pdb_id == ANCHOR else 1.4,
            alpha=1 if e.pdb_id == ANCHOR else 0.8,
        )
    ax.axvline(0, color=AXIS, lw=1, zorder=0)
    ax.set_xticks(range(-6, 7))
    ax.set_xlabel("offset: residue i on one layer paired with residue i + offset on the next")
    ax.set_ylabel("median Cα distance (Å)")
    ax.set_title("Every fibril is closest at offset 0: each residue sits on its own twin")
    ax.annotate(
        "2BEG",
        xy=(0, res[ANCHOR]["control"]["model_1"]["profile"]["0"]["median"]),
        xytext=(1.2, 4.3),
        fontsize=9,
        color=INK,
        arrowprops={"arrowstyle": "-", "color": INK2, "lw": 0.8},
    )
    _group_legend(ax, loc="upper center")
    fig.savefig(out)
    plt.close(fig)


def draw_all(out: Path = FIGURES) -> list[Path]:
    out.mkdir(parents=True, exist_ok=True)
    res = _load()
    jobs = {
        "01-meet.png": meet_figure,
        "02-ladder.png": ladder_figure,
        "03-clasp.png": clasp_figure,
        "04-shape.png": shape_figure,
        "04-ramachandran.png": ramachandran_figure,
        "05-control.png": control_figure,
    }
    paths = []
    for name, fn in jobs.items():
        fn(res, out / name)
        paths.append(out / name)
    return paths
