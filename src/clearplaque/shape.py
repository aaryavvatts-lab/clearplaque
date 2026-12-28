"""Project 4 - Check the shape.

Two questions about each molecule's shape:

1. Is it a beta strand? Two independent tests:
   * Backbone angles (phi, psi) inside the beta region of the Ramachandran plot, using the
     same box as the original post: -180 <= phi <= -45 and (psi >= 90 or psi <= -150).
   * DSSP, the standard hydrogen-bond-based assignment (Kabsch & Sander 1983), via pydssp.
     It runs on all the molecules at once, because the sheet's hydrogen bonds run between
     layers.
2. How does the layer fold? Each layer is viewed straight down the fibril's long axis, and
   folds are compared two ways (both over the residues the two structures share):
   * Packing contacts: which pairs of residues touch (any heavy atoms within
     ``CONTACT_CUTOFF``). Many fibrils are staggered - one strand of a molecule packs
     against a strand of the molecule above it - so contacts are counted between a middle
     layer and the layers right next to it as well as inside it. Two folds are then
     compared by the share of contacts they have in common (Jaccard index, 0 to 1).
     No superposition is needed. Contacts cannot tell a fold from its mirror image.
   * RMSD after the best rigid overlay of two stacked layers, using each residue's Calpha
     and Cbeta atoms. A single layer is nearly flat, so on its own its Calpha trace looks
     the same from both ends of the fibril. The Cbeta atoms show which way each side chain
     points, and the second layer fixes which face is up, so the overlay can tell a fold
     from its mirror image. Either layer may play "lower", whichever fits better, because
     a fibril has no top or bottom in the file.

The cross-sections are all drawn looking down the axis from a matching end. 2BEG is drawn
from the end its first chain sits at. Every other structure is then turned to match its
closest relative (by RMSD, joining them one at a time from 2BEG), so folds that agree are
drawn the same way round.
"""

from __future__ import annotations

from itertools import combinations

import numpy as np

from clearplaque.geometry import dihedral, kabsch_rmsd, perpendicular_basis
from clearplaque.ladder import fibril_axis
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
    ss = pydssp.assign(np.array(coords, dtype=float), out_type="c3", residue_index=np.array(index))
    out: dict[str, dict[int, str]] = {name: {} for name in model.chains}
    for (name, n), letter in zip(owners, ss, strict=True):
        out[name][n] = str(letter)
    return out


def middle_layers(model: Model) -> list[str]:
    return [pf.chains[len(pf) // 2] for pf in find_protofilaments(model)]


def cross_section(model: Model, view: int = 1) -> list[dict]:
    """The middle layer of every protofilament, seen straight down the long axis.

    ``view`` picks the end of the fibril the reader looks from: +1 looks along the way the
    first stack is listed, -1 from the other end (a mirror-image drawing). Coordinates are
    centred on the whole cross-section and turned, by a proper rotation, so its longest
    direction lies along x.
    """
    pfs = find_protofilaments(model)
    axis = view * fibril_axis(model, pfs)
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
        out.append({"chain": name, "residues": nums, "xy": [[float(x), float(y)] for x, y in p]})
    return out


def _touch(a, b, cutoff: float) -> bool:
    xa = np.array(list(a.atoms.values()))
    xb = np.array(list(b.atoms.values()))
    return bool(np.min(np.linalg.norm(xa[:, None, :] - xb[None, :, :], axis=-1)) < cutoff)


def fold_contacts(
    model: Model, pf: Protofilament, cutoff: float = CONTACT_CUTOFF
) -> set[tuple[int, int]]:
    """Residue pairs (i < j) that touch within the middle layer or across to a neighbour."""
    mid = len(pf) // 2
    layers = [model.chains[pf.chains[k]] for k in (mid - 1, mid, mid + 1) if 0 <= k < len(pf)]
    centre = model.chains[pf.chains[mid]]
    found = set()
    for i, j in combinations(centre.nums, 2):
        if j - i < CONTACT_MIN_SEPARATION:
            continue
        if any(
            i in a.residues and j in b.residues and _touch(a.residues[i], b.residues[j], cutoff)
            for a in layers
            for b in layers
        ):
            found.add((i, j))
    return found


def _middle(model: Model) -> tuple[Protofilament, Chain]:
    pf = find_protofilaments(model)[0]
    return pf, model.chains[pf.chains[len(pf) // 2]]


def _layer_pair(model: Model, step: int) -> tuple[Chain, Chain]:
    """The middle layer of the first stack and its neighbour ``step`` (+1 or -1) along it."""
    pf, mid = _middle(model)
    return mid, model.chains[pf.chains[len(pf) // 2 + step]]


def _overlay_atoms(layers: tuple[Chain, ...], ca_nums: list[int], cb_nums: list[int]) -> np.ndarray:
    return np.array(
        [c.atom(n, "CA") for c in layers for n in ca_nums]
        + [c.atom(n, "CB") for c in layers for n in cb_nums]
    )


def fold_rmsd(a: Model, b: Model) -> tuple[float, int]:
    """RMSD between two folds, and which way ``b`` runs relative to ``a``.

    Overlays the middle layer and the next one up of ``a`` on the middle layer of ``b``
    plus its neighbour on either side, and keeps the better fit. The second value is +1
    when ``b``'s stack runs the same way as ``a``'s in the files, -1 when it runs the other
    way.
    """
    la = _layer_pair(a, 1)
    best: tuple[float, int] | None = None
    for step in (1, -1):
        lb = _layer_pair(b, step)
        both = (*la, *lb)
        ca_nums = [n for n in la[0].nums if all(c.atom(n, "CA") is not None for c in both)]
        cb_nums = [n for n in ca_nums if all(c.atom(n, "CB") is not None for c in both)]
        r = kabsch_rmsd(_overlay_atoms(la, ca_nums, cb_nums), _overlay_atoms(lb, ca_nums, cb_nums))
        if best is None or r < best[0]:
            best = (float(r), step)
    assert best is not None
    return best


def fold_similarity(a: Model, b: Model) -> dict:
    """Compare the folds of two structures over the residues both contain."""
    pf_a, mol_a = _middle(a)
    pf_b, mol_b = _middle(b)
    common = [
        n
        for n in mol_a.nums
        if n in mol_b.residues
        and mol_a.atom(n, "CA") is not None
        and mol_b.atom(n, "CA") is not None
    ]
    keep = set(common)
    ca = {p for p in fold_contacts(a, pf_a) if p[0] in keep and p[1] in keep}
    cb = {p for p in fold_contacts(b, pf_b) if p[0] in keep and p[1] in keep}
    union = ca | cb
    rmsd, direction = fold_rmsd(a, b)
    return {
        "common_residues": len(common),
        "first": common[0],
        "last": common[-1],
        "contacts_a": len(ca),
        "contacts_b": len(cb),
        "shared_contacts": len(ca & cb),
        "contact_overlap": len(ca & cb) / len(union) if union else None,
        "rmsd": rmsd,
        "direction": direction,
    }


def shape(fibril: Fibril) -> dict:
    model = fibril.first
    pfs = find_protofilaments(model)
    # Beta region by backbone angles, pooled over every chain of every model.
    box_hits = box_total = 0
    dssp_e = dssp_total = 0
    per_residue_e: dict[int, list[int]] = {}
    for m in fibril.models:
        has_angles = {}
        for chain in m.chains.values():
            angles = phi_psi(chain)
            has_angles[chain.name] = set(angles)
            for phi, psi in angles.values():
                box_total += 1
                box_hits += in_beta_box(phi, psi)
        # DSSP is scored on the same residues as the angle test (both neighbours present),
        # so the two shares have the same denominator.
        for name, chain_ss in dssp_model(m).items():
            for n, letter in chain_ss.items():
                if n not in has_angles[name]:
                    continue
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
            {"chain": c.name, "residue": n, "phi": p, "psi": s}
            for c in model.chains.values()
            for n, (p, s) in phi_psi(c).items()
        ],
        "beta_box_fraction": box_hits / box_total,
        "dssp_strand_fraction": dssp_e / dssp_total,
        "dssp_per_residue": {n: float(np.mean(v)) for n, v in sorted(per_residue_e.items())},
        "cross_section": cross_section(model),
        "fold_contacts": sorted(fold_contacts(model, pfs[0])),
    }


def similarity_matrix(fibrils: dict[str, Fibril]) -> dict:
    """Pairwise fold comparison using model 1 of each structure."""
    ids = list(fibrils)
    pairs = {
        f"{a}|{b}": fold_similarity(fibrils[a].first, fibrils[b].first)
        for a, b in combinations(ids, 2)
    }
    return {"ids": ids, "pairs": pairs}


def view_directions(similarity: dict, start: str) -> dict[str, int]:
    """Which end of each fibril to draw its cross-section from (+1 or -1).

    ``start`` is drawn from +1. The others join one at a time, always the structure with
    the closest fold to one already placed (a minimum spanning tree on RMSD), and take the
    view that matches that relative.
    """

    def pair(a: str, b: str) -> dict:
        return similarity["pairs"].get(f"{a}|{b}") or similarity["pairs"][f"{b}|{a}"]

    view = {start: 1}
    while len(view) < len(similarity["ids"]):
        placed, new = min(
            ((p, q) for p in view for q in similarity["ids"] if q not in view),
            key=lambda t: (pair(*t)["rmsd"], t[1]),
        )
        view[new] = view[placed] * pair(placed, new)["direction"]
    return {i: view[i] for i in similarity["ids"]}
