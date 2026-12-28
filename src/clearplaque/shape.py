"""Project 4 - Check the shape.

Two questions about each molecule's shape:

1. Is it a beta strand? Two independent tests:
   * Backbone angles (phi, psi) inside the beta region of the Ramachandran plot, using the
     same box as the original post: -180 <= phi <= -45 and (psi >= 90 or psi <= -150).
   * DSSP, the standard hydrogen-bond-based assignment (Kabsch & Sander 1983), via pydssp.
     It runs on all the molecules at once, because the sheet's hydrogen bonds run between
     layers.
2. How does the layer fold? Each layer is viewed straight down the fibril's long axis, and
   folds are compared two ways:
   * Packing contacts: which pairs of residues touch (any heavy atoms within
     ``CONTACT_CUTOFF``). Many fibrils are staggered - one strand of a molecule packs
     against a strand of the molecule above it - so contacts are counted between a middle
     layer and the layers right next to it as well as inside it. Two folds are then
     compared by the share of contacts they have in common (Jaccard index, 0 to 1),
     using only residues both structures contain. No superposition is needed.
   * RMSD: how far apart one molecule's Calpha atoms sit from another's after the best
     rigid overlay, again over shared residues.
"""

from __future__ import annotations

from itertools import combinations

import numpy as np

from clearplaque.geometry import dihedral, kabsch_rmsd, perpendicular_basis
from clearplaque.ladder import protofilament_axis
from clearplaque.stacks import Protofilament, find_protofilaments
from clearplaque.structure import Chain, Fibril, Model

CONTACT_CUTOFF = 4.5  # Å between any heavy atoms of two residues
CONTACT_MIN_SEPARATION = 3  # skip residues this close along the chain (always touching)
BACKBONE = ("N", "CA", "C", "O")


def in_beta_box(phi: float, psi: float) -> bool:
    return -180.0 <= phi <= -45.0 and (psi >= 90.0 or psi <= -150.0)


def phi_psi(chain: Chain) -> dict[int, tuple[float, float]]:
    """phi and psi for every residue with both neighbours present."""
    out = {}
    for n in chain.nums:
        prev_c = chain.atom(n - 1, "C")
        nxt_n = chain.atom(n + 1, "N")
        here = [chain.atom(n, a) for a in ("N", "CA", "C")]
        if prev_c is None or nxt_n is None or any(x is None for x in here):
            continue
        phi = dihedral(prev_c, here[0], here[1], here[2])
        psi = dihedral(here[0], here[1], here[2], nxt_n)
        out[n] = (phi, psi)
    return out


def dssp_model(model: Model) -> dict[str, dict[int, str]]:
    """DSSP letter ('E' strand, 'H' helix, '-' other) for every residue of every chain."""
    import pydssp  # slow to import, so only when needed

    coords, index, owners = [], [], []
    for chain in model.chains.values():
        for n in chain.nums:
            atoms = [chain.atom(n, a) for a in BACKBONE]
            if any(a is None for a in atoms):
                continue
            coords.append(atoms)
            index.append(n)
            owners.append((chain.name, n))
    # Residue numbers restart for each chain, which pydssp reads as a chain break.
    ss = pydssp.assign(np.array(coords, dtype=float), out_type="c3",
                       residue_index=np.array(index))
    out: dict[str, dict[int, str]] = {name: {} for name in model.chains}
    for (name, n), letter in zip(owners, ss, strict=True):
        out[name][n] = str(letter)
    return out


def middle_layers(model: Model) -> list[str]:
    return [pf.chains[len(pf) // 2] for pf in find_protofilaments(model)]


def cross_section(model: Model) -> list[dict]:
    """The middle layer of every protofilament, seen straight down the long axis.

    Coordinates are centred on the whole cross-section and turned so its longest direction
    lies along x. Only proper rotations are used, so the view keeps its handedness.
    """
    pfs = find_protofilaments(model)
    stacked = [pf for pf in pfs if len(pf) > 1]
    axis = protofilament_axis(model, stacked[0])
    e1, e2 = perpendicular_basis(axis)
    layers = []
    for pf in pfs:
        chain = model.chains[pf.chains[len(pf) // 2]]
        nums = [n for n in chain.nums if chain.atom(n, "CA") is not None]
        xyz = np.array([chain.atom(n, "CA") for n in nums])
        layers.append((pf.chains[len(pf) // 2], nums, np.c_[xyz @ e1, xyz @ e2]))
    allpts = np.vstack([p for _, _, p in layers])
    centre = allpts.mean(axis=0)
    cov = np.cov((allpts - centre).T)
    _, vecs = np.linalg.eigh(cov)
    rot = vecs[:, ::-1]  # longest direction first
    if np.linalg.det(rot) < 0:
        rot[:, 1] *= -1
    out = []
    for name, nums, pts in layers:
        p = (pts - centre) @ rot
        out.append({"chain": name, "residues": nums,
                    "xy": [[round(float(x), 2), round(float(y), 2)] for x, y in p]})
    return out


def _touch(a, b, cutoff: float) -> bool:
    xa = np.array(list(a.atoms.values()))
    xb = np.array(list(b.atoms.values()))
    return bool(np.min(np.linalg.norm(xa[:, None, :] - xb[None, :, :], axis=-1)) < cutoff)


def fold_contacts(model: Model, pf: Protofilament,
                  cutoff: float = CONTACT_CUTOFF) -> set[tuple[int, int]]:
    """Residue pairs (i < j) that touch within the middle layer or across to a neighbour."""
    mid = len(pf) // 2
    layers = [model.chains[pf.chains[k]] for k in (mid - 1, mid, mid + 1) if 0 <= k < len(pf)]
    centre = model.chains[pf.chains[mid]]
    found = set()
    for i, j in combinations(centre.nums, 2):
        if j - i < CONTACT_MIN_SEPARATION:
            continue
        if any(i in a.residues and j in b.residues and _touch(a.residues[i], b.residues[j], cutoff)
               for a in layers for b in layers):
            found.add((i, j))
    return found


def _middle(model: Model) -> tuple[Protofilament, Chain]:
    pf = find_protofilaments(model)[0]
    return pf, model.chains[pf.chains[len(pf) // 2]]


def fold_similarity(a: Model, b: Model) -> dict:
    """Compare the folds of two structures over the residues both contain."""
    pf_a, mol_a = _middle(a)
    pf_b, mol_b = _middle(b)
    common = [n for n in mol_a.nums if n in mol_b.residues
              and mol_a.atom(n, "CA") is not None and mol_b.atom(n, "CA") is not None]
    keep = set(common)
    ca = {p for p in fold_contacts(a, pf_a) if p[0] in keep and p[1] in keep}
    cb = {p for p in fold_contacts(b, pf_b) if p[0] in keep and p[1] in keep}
    union = ca | cb
    rmsd = kabsch_rmsd(np.array([mol_a.atom(n, "CA") for n in common]),
                       np.array([mol_b.atom(n, "CA") for n in common]))
    return {
        "common_residues": len(common),
        "first": common[0],
        "last": common[-1],
        "contacts_a": len(ca),
        "contacts_b": len(cb),
        "shared_contacts": len(ca & cb),
        "contact_overlap": round(len(ca & cb) / len(union), 4) if union else None,
        "rmsd": round(rmsd, 3),
    }


def shape(fibril: Fibril) -> dict:
    model = fibril.first
    pfs = find_protofilaments(model)
    # Beta region by backbone angles, pooled over every chain of every model.
    box_hits = box_total = 0
    dssp_e = dssp_total = 0
    per_residue_e: dict[int, list[int]] = {}
    for m in fibril.models:
        for chain in m.chains.values():
            for phi, psi in phi_psi(chain).values():
                box_total += 1
                box_hits += in_beta_box(phi, psi)
        for chain_ss in dssp_model(m).values():
            for n, letter in chain_ss.items():
                dssp_total += 1
                dssp_e += letter == "E"
                per_residue_e.setdefault(n, []).append(letter == "E")
    # The original post's exact test: the middle molecule of model 1.
    middle = model.chains[pfs[0].chains[len(pfs[0]) // 2]]
    angles = phi_psi(middle)
    middle_hits = sum(in_beta_box(p, s) for p, s in angles.values())
    return {
        "pdb_id": fibril.pdb_id,
        "middle_chain": middle.name,
        "middle_chain_beta": middle_hits,
        "middle_chain_angles": len(angles),
        "ramachandran_model_1": [
            {"chain": c.name, "residue": n, "phi": round(p, 2), "psi": round(s, 2)}
            for c in model.chains.values() for n, (p, s) in phi_psi(c).items()
        ],
        "beta_box_fraction": round(box_hits / box_total, 4),
        "dssp_strand_fraction": round(dssp_e / dssp_total, 4),
        "dssp_per_residue": {n: round(float(np.mean(v)), 3)
                             for n, v in sorted(per_residue_e.items())},
        "cross_section": cross_section(model),
        "fold_contacts": sorted(fold_contacts(model, pfs[0])),
    }


def similarity_matrix(fibrils: dict[str, Fibril]) -> dict:
    """Pairwise fold comparison using model 1 of each structure."""
    ids = list(fibrils)
    pairs = {f"{a}|{b}": fold_similarity(fibrils[a].first, fibrils[b].first)
             for a, b in combinations(ids, 2)}
    return {"ids": ids, "pairs": pairs}
