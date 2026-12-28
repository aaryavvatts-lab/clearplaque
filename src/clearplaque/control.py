"""Project 5 - Run the control.

Is the 4.7 Å spacing special, or would any two residues on neighbouring layers sit that
close? Three checks answer it:

1. Offset profile. Pair residue i on one layer with residue i + offset on the next and
   measure the Calpha distance, for offsets -6 ... +6. If the molecules are stacked in
   register - each residue sitting right on top of its twin - the distance is smallest at
   offset 0 and grows on either side.
2. The original post's control. Average the distance over every mismatched pair (i on one
   layer, j != i on the next) and set it beside the matched pairs.
3. Hydrogen-bond register. Every backbone hydrogen bond between neighbouring layers is
   read off by residue number (see ``stacks.hydrogen_bonds`` for what counts as a bond).
   In a parallel in-register sheet, N of residue i bonds to O of residue i - 1 on the
   next layer, so the shift is 0. The shift is signed the same way as the offset profile:
   +S means residue i + S of the upper layer sits over residue i of the lower one. Bonds
   donated upward give ``acceptor - donor + 1`` and bonds donated downward give
   ``donor - acceptor - 1``, so a shifted stack reads +S both ways.

A model counts as in register when both the distance profile and the hydrogen bonds put
the best match at offset 0. Both are read at the median or the most common value, so they
describe the typical residue, not every single one.
"""

from __future__ import annotations

from collections import Counter

import numpy as np

from clearplaque.stacks import Protofilament, find_protofilaments, hydrogen_bonds
from clearplaque.structure import Chain, Fibril, Model

MAX_OFFSET = 6


def _ca(chain: Chain, n: int):
    return chain.atom(n, "CA") if n in chain.residues else None


def offset_profile(
    model: Model, pfs: list[Protofilament], max_offset: int = MAX_OFFSET
) -> dict[int, dict]:
    """Calpha distance from residue i on a layer to residue i + offset on the next one."""
    pooled: dict[int, list[float]] = {k: [] for k in range(-max_offset, max_offset + 1)}
    for pf in pfs:
        for lo_name, up_name in pf.layer_pairs:
            lo, up = model.chains[lo_name], model.chains[up_name]
            for i in lo.nums:
                a = _ca(lo, i)
                if a is None:
                    continue
                for k in pooled:
                    b = _ca(up, i + k)
                    if b is not None:
                        pooled[k].append(float(np.linalg.norm(a - b)))
    return {
        k: {"mean": float(np.mean(v)), "median": float(np.median(v)), "n": len(v)}
        for k, v in pooled.items()
        if v
    }


def mismatched_pairs(model: Model, pfs: list[Protofilament]) -> dict:
    """The original post's control: matched (i to i) versus mismatched (i to j != i)."""
    matched, mismatched = [], []
    for pf in pfs:
        for lo_name, up_name in pf.layer_pairs:
            lo, up = model.chains[lo_name], model.chains[up_name]
            nums = [n for n in lo.nums if _ca(lo, n) is not None and _ca(up, n) is not None]
            a = np.array([lo.atom(n, "CA") for n in nums])
            b = np.array([up.atom(n, "CA") for n in nums])
            d = np.linalg.norm(a[:, None, :] - b[None, :, :], axis=-1)
            on = np.eye(len(nums), dtype=bool)
            matched.extend(d[on].tolist())
            mismatched.extend(d[~on].tolist())
    return {
        "matched_mean": float(np.mean(matched)),
        "matched_n": len(matched),
        "mismatched_mean": float(np.mean(mismatched)),
        "mismatched_min": float(np.min(mismatched)),
        "mismatched_n": len(mismatched),
    }


def register_shift(hb, lower: str) -> int:
    """Signed register shift from one bond between a lower and an upper layer."""
    if hb.donor_chain == lower:
        return hb.acceptor_res - hb.donor_res + 1
    return hb.donor_res - hb.acceptor_res - 1


def hbond_register(model: Model, pfs: list[Protofilament]) -> dict:
    """Register shift read from every backbone hydrogen bond between neighbouring layers."""
    shifts = Counter()
    for pf in pfs:
        for lo_name, up_name in pf.layer_pairs:
            for hb in hydrogen_bonds(model.chains[lo_name], model.chains[up_name]):
                shifts[register_shift(hb, lo_name)] += 1
    total = sum(shifts.values())
    return {
        "counts": {str(k): v for k, v in sorted(shifts.items())},
        "total": total,
        "mode": shifts.most_common(1)[0][0] if total else None,
        "share_in_register": shifts[0] / total if total else None,
    }


def _model_control(model: Model) -> dict:
    pfs = find_protofilaments(model)
    prof = offset_profile(model, pfs)
    best = min(prof, key=lambda k: prof[k]["median"])
    hb = hbond_register(model, pfs)
    return {
        "best_offset": best,
        "profile": {str(k): v for k, v in prof.items()},
        "mismatched": mismatched_pairs(model, pfs),
        "hbond": hb,
        "in_register": best == 0 and hb["mode"] == 0,
    }


def control(fibril: Fibril) -> dict:
    per_model = [_model_control(m) for m in fibril.models]
    ok = sum(r["in_register"] for r in per_model)
    shares = [r["hbond"]["share_in_register"] for r in per_model]
    return {
        "models": len(per_model),
        "models_in_register": ok,
        "verdict": "in register" if ok == len(per_model) else "mixed",
        "hbond_share_in_register": {
            "min": min(shares),
            "max": max(shares),
            "mean": float(np.mean(shares)),
        },
        "model_1": per_model[0],
        "per_model": [
            {
                "model": m.index + 1,
                "best_offset": r["best_offset"],
                "hbond_mode": r["hbond"]["mode"],
                "hbond_share_in_register": r["hbond"]["share_in_register"],
                "in_register": r["in_register"],
            }
            for m, r in zip(fibril.models, per_model, strict=True)
        ],
    }
