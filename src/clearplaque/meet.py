"""Project 1 - Meet the fibril.

Count what is in each file: how many molecules, how they are stacked, which part of the
40- or 42-residue peptide the model includes, and how much of that part is greasy
(hydrophobic).

A residue being in the model does not mean the data pinned it down. Cryo-EM models only
include residues seen in the density map. NMR entries hold several models, each fitting
the data; where they agree, the residue is well defined, and where they splay apart (often
the first few residues) it is not. So for multi-model entries the project also measures
each residue's spread: how far its Calpha moves between models after they are overlaid.
A residue counts as well defined when that spread is at most ``WELL_DEFINED_SPREAD``.
"""

from __future__ import annotations

import numpy as np

from clearplaque.geometry import kabsch_transform
from clearplaque.panel import Entry
from clearplaque.stacks import find_protofilaments
from clearplaque.structure import Fibril

WELL_DEFINED_SPREAD = 2.0  # Å, root-mean-square Calpha spread between models

# Human amyloid-beta 1-42 (UniProt P05067, residues 672-713).
ABETA42 = "DAEFRHDSGYEVHHQKLVFFAEDVGSNKGAIIGLMVGGVVIA"

# Same definition the original post used: Ala, Val, Ile, Leu, Met, Phe, Trp, Cys.
HYDROPHOBIC = "AVILMFWC"


def residue_spread(fibril: Fibril) -> dict[int, float] | None:
    """Root-mean-square Calpha spread of each residue across models, or None for one model.

    Uses the middle molecule of the first stack. The overlay is refined so loose ends do
    not tilt it: fit on every residue, keep the steadier half, refit, then refit on exactly
    the residues that pass ``WELL_DEFINED_SPREAD``, until that set stops changing.
    """
    if len(fibril.models) < 2:
        return None
    pf = find_protofilaments(fibril.first)[0]
    name = pf.chains[len(pf) // 2]
    chains = [m.chains[name] for m in fibril.models if name in m.chains]
    nums = [n for n in chains[0].nums if all(c.atom(n, "CA") is not None for c in chains)]
    xyz = np.array([[c.atom(n, "CA") for n in nums] for c in chains])  # models x residues x 3

    def spread(core: np.ndarray) -> np.ndarray:
        f = np.array([kabsch_transform(xyz[0][core], m[core])(m) for m in xyz])
        return np.sqrt(((f - f.mean(axis=0)) ** 2).sum(axis=-1).mean(axis=0))

    core = np.ones(len(nums), dtype=bool)
    for step in range(10):
        s = spread(core)
        new = s <= (np.median(s) if step == 0 else WELL_DEFINED_SPREAD)
        if new.sum() < 8:
            new = s <= np.sort(s)[min(7, len(s) - 1)]  # always fit on at least 8 residues
        if np.array_equal(new, core):
            break
        core = new
    return {n: float(v) for n, v in zip(nums, spread(core), strict=True)}


def meet(fibril: Fibril, entry: Entry) -> dict:
    model = fibril.first
    pfs = find_protofilaments(model)
    first_chain = model.chains[pfs[0].chains[0]]
    nums = first_chain.nums
    seq = first_chain.sequence
    first, last = nums[0], nums[-1]
    contiguous = nums == list(range(first, last + 1))
    reference = ABETA42[: entry.length][first - 1 : last] if contiguous else None
    # Every chain in every model should hold the same residues; list any that do not.
    differences = [
        {
            "model": m.index + 1,
            "chain": c.name,
            "missing": sorted(set(nums) - set(c.nums)),
            "extra": sorted(set(c.nums) - set(nums)),
        }
        for m in fibril.models
        for c in m.chains.values()
        if c.nums != nums or c.sequence != seq
    ]
    hydrophobic = sum(ch in HYDROPHOBIC for ch in seq)
    spread = residue_spread(fibril)
    if spread is None:
        well = list(nums)  # one model: every residue in it was placed in the density map
    else:
        well = [n for n in nums if spread.get(n, np.inf) <= WELL_DEFINED_SPREAD]
    return {
        "pdb_id": fibril.pdb_id,
        "models": len(fibril.models),
        "molecules": len(model.chains),
        "protofilaments": len(pfs),
        "layers_per_protofilament": [len(p) for p in pfs],
        "stacks": [list(p.chains) for p in pfs],
        "first_residue": first,
        "last_residue": last,
        "residues_per_molecule": len(nums),
        "contiguous": contiguous,
        "peptide_length": entry.length,
        "missing_start": first - 1,
        "missing_end": entry.length - last,
        "modelled_fraction": len(nums) / entry.length,
        "well_defined_first": well[0] if well else None,
        "well_defined_last": well[-1] if well else None,
        "well_defined_residues": len(well),
        "well_defined_fraction": len(well) / entry.length,
        "residue_spread": spread,
        "sequence": seq,
        "matches_reference_sequence": seq == reference,
        "identical_chains": not differences,
        "chain_differences": differences,
        "hydrophobic": hydrophobic,
        "hydrophobic_fraction": hydrophobic / len(seq),
    }
