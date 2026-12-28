"""Project 3 - Find the clasp.

A salt bridge is a negatively charged group (the acid on Asp or Glu, or the free carboxyl
at the very end of the peptide) sitting next to a positively charged one (the amine on Lys
or Arg, or the free amine at the very start). The project maps every salt bridge in every
model and says where it reaches: within one molecule, to the next layer up or down, further
along the stack, or across to the neighbouring protofilament.

Definition used: any acid oxygen within ``SALT_BRIDGE_CUTOFF`` of any base nitrogen
(Barlow & Thornton, J Mol Biol 1983). Histidine is left out because its charge depends on pH.
The chain ends count only when the real first (Asp1) or last (Ala40/Ala42) residue is in the
model, and the last one also needs its terminal oxygen (OXT). A residue is never paired with
itself. Distances are kept to three decimals so they are rounded only once, when shown.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass

import numpy as np

from clearplaque.panel import Entry
from clearplaque.stacks import find_protofilaments
from clearplaque.structure import Chain, Fibril, Model

SALT_BRIDGE_CUTOFF = 4.0  # Å

ACID_ATOMS = {"ASP": ("OD1", "OD2"), "GLU": ("OE1", "OE2")}
BASE_ATOMS = {"LYS": ("NZ",), "ARG": ("NE", "NH1", "NH2")}

RELATIONS = ("within", "next", "far", "across")


@dataclass(frozen=True)
class Site:
    chain: str
    num: int
    label: str  # e.g. "D23", "K28", "A42 end", "D1 start"
    xyz: np.ndarray


@dataclass(frozen=True)
class Bridge:
    acid: Site
    base: Site
    distance: float
    relation: str
    layer_step: int  # base layer minus acid layer (0 = same layer)

    @property
    def kind(self) -> str:
        return f"{self.acid.label}–{self.base.label}"


def _sites(chain: Chain, length: int) -> tuple[list[Site], list[Site]]:
    acids, bases = [], []
    for num, res in chain.residues.items():
        tag = f"{res.letter}{num}"
        if res.name in ACID_ATOMS:
            xyz = [res.atoms[a] for a in ACID_ATOMS[res.name] if a in res.atoms]
            if xyz:
                acids.append(Site(chain.name, num, tag, np.array(xyz)))
        if res.name in BASE_ATOMS:
            xyz = [res.atoms[a] for a in BASE_ATOMS[res.name] if a in res.atoms]
            if xyz:
                bases.append(Site(chain.name, num, tag, np.array(xyz)))
        if num == length and "OXT" in res.atoms:
            acids.append(Site(chain.name, num, f"{tag} end",
                              np.array([res.atoms["O"], res.atoms["OXT"]])))
        if num == 1 and "N" in res.atoms:
            bases.append(Site(chain.name, num, f"{tag} start", np.array([res.atoms["N"]])))
    return acids, bases


def _placement(model: Model) -> dict[str, tuple[int, int]]:
    """chain name -> (protofilament index, layer index within it)."""
    place = {}
    for p, pf in enumerate(find_protofilaments(model)):
        for layer, name in enumerate(pf.chains):
            place[name] = (p, layer)
    return place


def _min_dist(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.min(np.linalg.norm(a[:, None, :] - b[None, :, :], axis=-1)))


def find_bridges(model: Model, length: int, cutoff: float = SALT_BRIDGE_CUTOFF) -> list[Bridge]:
    place = _placement(model)
    acids, bases = [], []
    for chain in model.chains.values():
        a, b = _sites(chain, length)
        acids += a
        bases += b
    out = []
    for acid in acids:
        for base in bases:
            if acid.chain == base.chain and acid.num == base.num:
                continue  # Asp1's own side chain next to its own start is not a bridge
            d = _min_dist(acid.xyz, base.xyz)
            if d > cutoff:
                continue
            (pa, la), (pb, lb) = place[acid.chain], place[base.chain]
            if acid.chain == base.chain:
                rel = "within"
            elif pa != pb:
                rel = "across"
            elif abs(la - lb) == 1:
                rel = "next"
            else:
                rel = "far"
            out.append(Bridge(acid, base, d, rel, lb - la))
    return out


def d23_k28(model: Model) -> dict | None:
    """Closest Asp23 acid oxygen to Lys28 NZ: within each molecule and between layers."""
    pfs = find_protofilaments(model)

    def gap(acid_chain: Chain, base_chain: Chain) -> float | None:
        d = acid_chain.residues.get(23)
        k = base_chain.residues.get(28)
        if d is None or k is None or d.name != "ASP" or k.name != "LYS" or "NZ" not in k.atoms:
            return None
        ox = [d.atoms[a] for a in ("OD1", "OD2") if a in d.atoms]
        if not ox:
            return None
        return _min_dist(np.array(ox), np.array([k.atoms["NZ"]]))

    same, up, down = [], [], []
    for pf in pfs:
        for name in pf.chains:
            same.append(gap(model.chains[name], model.chains[name]))
        for lo, hi in pf.layer_pairs:
            up.append(gap(model.chains[lo], model.chains[hi]))    # D23 below, K28 above
            down.append(gap(model.chains[hi], model.chains[lo]))  # D23 above, K28 below
    if all(x is None for x in same):
        return None
    return {"same_molecule": same, "d23_below_k28_above": up, "d23_above_k28_below": down}


def _clean(values: list) -> list[float]:
    return [v for v in values if v is not None]


def clasp(fibril: Fibril, entry: Entry) -> dict:
    per_model = [find_bridges(m, entry.length) for m in fibril.models]
    n_models = len(fibril.models)

    # Every bridge type, with how often it appears.
    counts: dict[tuple[str, str], list[int]] = defaultdict(lambda: [0] * n_models)
    dists: dict[tuple[str, str], list[float]] = defaultdict(list)
    for mi, bridges in enumerate(per_model):
        for b in bridges:
            counts[(b.kind, b.relation)][mi] += 1
            dists[(b.kind, b.relation)].append(b.distance)

    model = fibril.first
    pfs = find_protofilaments(model)
    molecules = len(model.chains)
    layer_pairs = sum(len(pf.layer_pairs) for pf in pfs)
    types = []
    for (kind, rel), c in counts.items():
        per_model_mean = float(np.mean(c))
        if rel == "within":
            share = per_model_mean / molecules
        elif rel == "next":
            share = per_model_mean / layer_pairs if layer_pairs else None
        else:
            share = None
        types.append({
            "kind": kind,
            "relation": rel,
            "mean_per_model": round(per_model_mean, 3),
            "models_with_it": sum(x > 0 for x in c),
            "share": None if share is None else round(min(share, 1.0), 3),
            "median_distance": round(float(np.median(dists[(kind, rel)])), 3),
        })
    types.sort(key=lambda t: (-t["mean_per_model"], t["kind"], t["relation"]))

    by_relation = {
        rel: float(np.mean([sum(b.relation == rel for b in bridges) for bridges in per_model]))
        for rel in RELATIONS
    }

    dk_models = [d23_k28(m) for m in fibril.models]
    dk = None
    if dk_models[0] is not None:
        pooled = {k: [v for r in dk_models if r for v in _clean(r[k])] for k in dk_models[0]}
        dk = {
            "model_1": {k: [None if v is None else round(v, 3) for v in vals]
                        for k, vals in dk_models[0].items()},
            "median": {k: round(float(np.median(v)), 3) if v else None for k, v in pooled.items()},
            "share_under_cutoff": {
                k: round(float(np.mean(np.asarray(v) <= SALT_BRIDGE_CUTOFF)), 3) if v else None
                for k, v in pooled.items()
            },
        }

    return {
        "pdb_id": fibril.pdb_id,
        "cutoff": SALT_BRIDGE_CUTOFF,
        "per_model_by_relation": by_relation,
        "bridge_types": types,
        "d23_k28": dk,
        "model_1_bridges": [
            {"kind": b.kind, "relation": b.relation, "acid_chain": b.acid.chain,
             "base_chain": b.base.chain, "distance": round(b.distance, 3),
             "layer_step": b.layer_step}
            for b in per_model[0]
        ],
    }
