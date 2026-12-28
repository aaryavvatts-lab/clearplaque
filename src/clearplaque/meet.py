"""Project 1 - Meet the fibril.

Count what is in each file: how many molecules, how they are stacked, which part of the
42-residue peptide is solid enough to place, and how much of that part is greasy
(hydrophobic).
"""

from __future__ import annotations

from clearplaque.panel import Entry
from clearplaque.stacks import find_protofilaments
from clearplaque.structure import Fibril

# Human amyloid-beta 1-42 (UniProt P05067, residues 672-713).
ABETA42 = "DAEFRHDSGYEVHHQKLVFFAEDVGSNKGAIIGLMVGGVVIA"

# Same definition the original post used: Ala, Val, Ile, Leu, Met, Phe, Trp, Cys.
HYDROPHOBIC = "AVILMFWC"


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
        "ordered_fraction": round(len(nums) / entry.length, 4),
        "sequence": seq,
        "matches_reference_sequence": seq == reference,
        "identical_chains": not differences,
        "chain_differences": differences,
        "hydrophobic": hydrophobic,
        "hydrophobic_fraction": round(hydrophobic / len(seq), 4),
    }
