"""Project 5 - Run the control.

Is the 4.7 Å spacing special, or would any two residues on neighbouring layers sit that
close? Three checks answer it:

1. Offset profile. Pair residue i on one layer with residue i + offset on the next and
   measure the Calpha distance, for offsets -6 ... +6. If the molecules are stacked in
   register - each residue sitting right on top of its twin - the distance is smallest at
   offset 0 and grows on either side.
2. The original post's control. Average the distance over every mismatched pair (i on one
   layer, j != i on the next) and set it beside the matched pairs.
3. Hydrogen-bond register. Every backbone N...O hydrogen bond between neighbouring layers
   is read off directly, with no assumption about register. In a parallel in-register
   sheet, N of residue i bonds to O of residue i - 1 on the next layer (and O of residue i
   to N of i + 1), so ``acceptor - donor + 1`` is 0. Any other value means the layers are
   shifted against each other by that many residues.

A model counts as in register when both the distance profile and the hydrogen bonds put
the best match at offset 0.
"""

from __future__ import annotations

from collections import Counter

import numpy as np

from clearplaque.stacks import Protofilament, backbone_hbonds, find_protofilaments
from clearplaque.structure import Chain, Fibril, Model

MAX_OFFSET = 6


def _ca(chain: Chain, n: int):
    return chain.atom(n, "CA") if n in chain.residues else None


def offset_profile(model: Model, pfs: list[Protofilament],
                   max_offset: int = MAX_OFFSET) -> dict[int, dict]:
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
        for k, v in pooled.items() if v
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


def hbond_register(model: Model, pfs: list[Protofilament]) -> dict:
    """Register shift read from every backbone hydrogen bond between neighbouring layers."""
    shifts = Counter()
    for pf in pfs:
        for lo_name, up_name in pf.layer_pairs:
            for hb in backbone_hbonds(model.chains[lo_name], model.chains[up_name]):
                shifts[hb.acceptor_res - hb.donor_res + 1] += 1
    total = sum(shifts.values())
    return {
        "counts": {str(k): v for k, v in sorted(shifts.items())},
        "total": total,
        "mode": shifts.most_common(1)[0][0] if total else None,
        "share_in_register": round(shifts[0] / total, 4) if total else None,
    }


def _model_control(model: Model) -> dict:
    pfs = find_protofilaments(model)
    prof = offset_profile(model, pfs)
    best = min(prof, key=lambda k: prof[k]["median"])
    hb = hbond_register(model, pfs)
    return {
        "best_offset": best,
        "profile": {str(k): {kk: round(vv, 3) if isinstance(vv, float) else vv
                             for kk, vv in v.items()} for k, v in prof.items()},
        "mismatched": {k: round(v, 3) if isinstance(v, float) else v
                       for k, v in mismatched_pairs(model, pfs).items()},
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
        "hbond_share_in_register": {"min": min(shares), "max": max(shares),
                                    "mean": round(float(np.mean(shares)), 4)},
        "model_1": per_model[0],
        "per_model": [{"model": m.index, "best_offset": r["best_offset"],
                       "hbond_mode": r["hbond"]["mode"],
                       "hbond_share_in_register": r["hbond"]["share_in_register"],
                       "in_register": r["in_register"]}
                      for m, r in zip(fibril.models, per_model, strict=True)],
    }
