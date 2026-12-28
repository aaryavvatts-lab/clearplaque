"""Project 2 - Measure the ladder.

The measurement is the Calpha spacing: the distance between the same residue's Calpha
atom on neighbouring layers (the number in the original post). Two companion numbers come
from the same layers:

* Hydrogen-bond length - distance from each backbone N on one layer to the C=O it bonds
  with on the next. It is a different quantity (about 2.8-3.7 Å, not 4.7), and it checks
  that neighbouring layers really are hydrogen-bonded to each other.
* Rise along the axis - the part of each Calpha step that runs along the fibril's long
  axis (median over residues, so loose ends cannot drag it). It uses the same Calpha steps
  as the spacing, so it is not a separate measurement; the gap between the two shows how
  much the layers twist and slide sideways as they stack.

The long axis is the fibril's, not one stack's: in a twisted fibril each stack winds round
the axis, so its own path leans a few degrees. The steps of every stack in the model are
averaged (pointing the same way) into one axis. With a single stack, the stack's own
direction is used.

Some residues - loops and loose ends - peel away from the stack. A residue counts as part
of the ladder when its Calpha spacing is under ``LADDER_CUTOFF``; ideal stacked strands sit
at about 4.7-4.9 Å.

Spreads are population standard deviations (numpy's default), as in the original post.
"""

from __future__ import annotations

import numpy as np

from clearplaque.geometry import unit
from clearplaque.stacks import Protofilament, find_protofilaments
from clearplaque.structure import Chain, Fibril, Model

LADDER_CUTOFF = 5.5  # Å


def _common(a: Chain, b: Chain, atom: str = "CA") -> list[int]:
    return [
        n
        for n in a.nums
        if n in b.residues and a.atom(n, atom) is not None and b.atom(n, atom) is not None
    ]


def ca_spacings(model: Model, pfs: list[Protofilament]) -> list[dict]:
    out = []
    for pf in pfs:
        for lo_name, up_name in pf.layer_pairs:
            lo, up = model.chains[lo_name], model.chains[up_name]
            d = {
                n: float(np.linalg.norm(lo.atom(n, "CA") - up.atom(n, "CA")))
                for n in _common(lo, up)
            }
            out.append({"lower": lo_name, "upper": up_name, "distances": d})
    return out


def _nh_o(donor: Chain, acceptor: Chain, i: int) -> float | None:
    n = donor.atom(i, "N")
    o = acceptor.atom(i - 1, "O")
    if n is None or o is None or donor.residues[i].name == "PRO":
        return None
    return float(np.linalg.norm(n - o))


def hbond_lengths(model: Model, pfs: list[Protofilament]) -> list[dict]:
    """For each residue i, the N(i)...O(i-1) distance across neighbouring layers.

    In a stacked sheet the N-H of residue i points at the C=O of residue i-1 on the next
    layer, alternately upward and downward along the strand, so both directions are
    measured and the shorter one is the bond.
    """
    out = []
    for pf in pfs:
        for lo_name, up_name in pf.layer_pairs:
            lo, up = model.chains[lo_name], model.chains[up_name]
            d = {}
            for i in lo.nums:
                if i not in up.residues or (i - 1) not in lo.residues or (i - 1) not in up.residues:
                    continue
                cands = [x for x in (_nh_o(lo, up, i), _nh_o(up, lo, i)) if x is not None]
                if cands:
                    d[i] = min(cands)
            out.append({"lower": lo_name, "upper": up_name, "distances": d})
    return out


def _centroid(chain: Chain, nums: list[int]) -> np.ndarray:
    return np.mean([chain.atom(n, "CA") for n in nums], axis=0)


def protofilament_axis(model: Model, pf: Protofilament) -> np.ndarray:
    """Direction of one stack: the average step from each layer's centre to the next."""
    return unit(np.mean(_steps(model, pf), axis=0))


def _steps(model: Model, pf: Protofilament) -> list[np.ndarray]:
    out = []
    for lo_name, up_name in pf.layer_pairs:
        lo, up = model.chains[lo_name], model.chains[up_name]
        nums = _common(lo, up)
        out.append(_centroid(up, nums) - _centroid(lo, nums))
    return out


def fibril_axis(model: Model, pfs: list[Protofilament]) -> np.ndarray:
    """Long axis of the whole fibril, pointing the way the first stack is listed.

    Every stack's layer-to-layer steps are averaged, each stack turned to point the same
    way as the first. Stacks related by the fibril's symmetry lean in opposite directions,
    so their lean cancels and the average lies along the true axis.
    """
    stacked = [pf for pf in pfs if len(pf) > 1]
    ref = np.mean(_steps(model, stacked[0]), axis=0)
    total = np.zeros(3)
    for pf in stacked:
        steps = _steps(model, pf)
        sign = 1.0 if np.dot(np.mean(steps, axis=0), ref) >= 0 else -1.0
        total += sign * np.sum(steps, axis=0)
    return unit(total)


def rises(model: Model, pfs: list[Protofilament]) -> list[float]:
    """For each pair of neighbouring layers, the median distance its residues move along
    the fibril's long axis."""
    out = []
    axis = fibril_axis(model, pfs)
    for pf in pfs:
        if len(pf) < 2:
            continue
        along = axis if np.dot(np.mean(_steps(model, pf), axis=0), axis) >= 0 else -axis
        for lo_name, up_name in pf.layer_pairs:
            lo, up = model.chains[lo_name], model.chains[up_name]
            moves = [np.dot(up.atom(n, "CA") - lo.atom(n, "CA"), along) for n in _common(lo, up)]
            out.append(float(np.median(moves)))
    return out


def _stats(values: list[float]) -> dict:
    a = np.asarray(values, dtype=float)
    return {
        "mean": float(a.mean()),
        "sd": float(a.std()),
        "median": float(np.median(a)),
        "min": float(a.min()),
        "max": float(a.max()),
        "n": int(a.size),
    }


def _model_summary(model: Model) -> tuple[dict, list[dict]]:
    pfs = find_protofilaments(model)
    spacing = ca_spacings(model, pfs)
    hb = hbond_lengths(model, pfs)
    rise = rises(model, pfs)
    ca_values = [d for p in spacing for d in p["distances"].values()]
    hb_values = [d for p in hb for d in p["distances"].values()]
    s = _stats(ca_values)
    hs = _stats(hb_values)
    s.update(
        hbond_mean=hs["mean"],
        hbond_sd=hs["sd"],
        hbond_median=hs["median"],
        hbond_n=hs["n"],
        hbond_fraction_under_3_5=float(np.mean(np.asarray(hb_values) < 3.5)),
        in_ladder_fraction=float(np.mean(np.asarray(ca_values) < LADDER_CUTOFF)),
        rise_mean=float(np.mean(rise)),
        rise_sd=float(np.std(rise)),
    )
    return s, spacing


def ladder(fibril: Fibril) -> dict:
    per_model = []
    first_pairs: list[dict] = []
    for model in fibril.models:
        summary, pairs = _model_summary(model)
        per_model.append(summary)
        if model is fibril.first:
            first_pairs = pairs
    # Per-residue profile for model 1: average over every neighbouring pair of layers.
    by_res: dict[int, list[float]] = {}
    for p in first_pairs:
        for n, d in p["distances"].items():
            by_res.setdefault(n, []).append(d)
    profile = {n: float(np.mean(v)) for n, v in sorted(by_res.items())}
    means = [m["mean"] for m in per_model]
    pooled = []
    for model in fibril.models:
        pooled.extend(
            d
            for p in ca_spacings(model, find_protofilaments(model))
            for d in p["distances"].values()
        )
    return {
        "pdb_id": fibril.pdb_id,
        "model_1": per_model[0],
        "pairs_model_1": [
            {
                "lower": p["lower"],
                "upper": p["upper"],
                "mean": float(np.mean(list(p["distances"].values()))),
            }
            for p in first_pairs
        ],
        "profile": profile,
        "ensemble": {
            "models": len(per_model),
            "mean_of_model_means": float(np.mean(means)),
            "min_model_mean": float(np.min(means)),
            "max_model_mean": float(np.max(means)),
            "pooled": _stats(pooled),
            "pooled_in_ladder_fraction": float(np.mean(np.asarray(pooled) < LADDER_CUTOFF)),
            "hbond_mean_of_model_means": float(np.mean([m["hbond_mean"] for m in per_model])),
            "rise_mean_of_model_means": float(np.mean([m["rise_mean"] for m in per_model])),
        },
        "per_model": per_model,
    }
