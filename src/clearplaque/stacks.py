"""Find which molecules sit on top of each other.

A fibril is a stack of flat peptide layers. Neighbouring layers are glued together by
backbone hydrogen bonds (an N-H on one layer pointing at a C=O on the next). Molecules
that sit side by side in different protofilaments share almost none of these bonds.

So two chains count as neighbouring layers when they share at least
``STACK_MIN_HBONDS`` backbone N...O contacts closer than ``HBOND_MAX_DIST``. This test
does not assume which residue lines up with which, so the register test in project 5
stays independent of how the stacks were found.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations

import numpy as np

from clearplaque.structure import Chain, Model

HBOND_MAX_DIST = 3.5  # Å, backbone N to O; a standard cutoff for a hydrogen bond
STACK_MIN_HBONDS = 6  # real neighbouring layers share 12-41 in this panel, other pairs 0-1


class StackError(ValueError):
    """Raised when the hydrogen-bond graph is not a clean set of stacks."""


@dataclass(frozen=True)
class HBond:
    donor_chain: str
    donor_res: int
    acceptor_chain: str
    acceptor_res: int
    distance: float


def _backbone(chain: Chain, atom: str) -> tuple[list[int], np.ndarray]:
    nums, xyz = [], []
    for num, res in chain.residues.items():
        if atom == "N" and res.name == "PRO":
            continue  # proline has no N-H to donate
        pos = res.atoms.get(atom)
        if pos is not None:
            nums.append(num)
            xyz.append(pos)
    return nums, np.array(xyz, dtype=float).reshape(-1, 3)


def _one_way(donor: Chain, acceptor: Chain, max_dist: float) -> list[HBond]:
    dn, dx = _backbone(donor, "N")
    an, ax = _backbone(acceptor, "O")
    if len(dn) == 0 or len(an) == 0:
        return []
    d = np.linalg.norm(dx[:, None, :] - ax[None, :, :], axis=-1)
    hits = np.argwhere(d < max_dist)
    return [
        HBond(donor.name, dn[i], acceptor.name, an[j], float(d[i, j])) for i, j in hits
    ]


def backbone_hbonds(a: Chain, b: Chain, max_dist: float = HBOND_MAX_DIST) -> list[HBond]:
    """All backbone N...O contacts under ``max_dist`` between two different chains."""
    return _one_way(a, b, max_dist) + _one_way(b, a, max_dist)


@dataclass(frozen=True)
class Protofilament:
    """One stack of layers, listed bottom to top."""

    chains: tuple[str, ...]

    @property
    def layer_pairs(self) -> list[tuple[str, str]]:
        return list(zip(self.chains, self.chains[1:], strict=False))

    def __len__(self) -> int:
        return len(self.chains)


def stack_graph(model: Model, min_hbonds: int = STACK_MIN_HBONDS) -> dict[str, set[str]]:
    graph: dict[str, set[str]] = {name: set() for name in model.chains}
    for x, y in combinations(model.chains, 2):
        if len(backbone_hbonds(model.chains[x], model.chains[y])) >= min_hbonds:
            graph[x].add(y)
            graph[y].add(x)
    return graph


def find_protofilaments(model: Model, min_hbonds: int = STACK_MIN_HBONDS) -> list[Protofilament]:
    """Split a model into ordered stacks of layers.

    Each stack must be a simple chain of neighbours (every layer touches at most two
    others and there are no loops). Stacks start from the end that appears first in the
    file, and are listed in file order.
    """
    graph = stack_graph(model, min_hbonds)
    order = {name: i for i, name in enumerate(model.chain_order)}
    seen: set[str] = set()
    result: list[Protofilament] = []
    for name in model.chain_order:
        if name in seen:
            continue
        component, todo = set(), [name]
        while todo:
            n = todo.pop()
            if n in component:
                continue
            component.add(n)
            todo.extend(graph[n] - component)
        if any(len(graph[n]) > 2 for n in component):
            raise StackError(f"layer touches more than two others in {sorted(component)}")
        ends = [n for n in component if len(graph[n]) <= 1]
        if len(component) > 1 and len(ends) != 2:
            raise StackError(f"stack forms a loop: {sorted(component)}")
        start = min(ends, key=order.__getitem__)
        path, prev = [start], None
        while len(path) < len(component):
            nxt = [n for n in graph[path[-1]] if n != prev]
            prev = path[-1]
            path.append(nxt[0])
        seen |= component
        result.append(Protofilament(tuple(path)))
    result.sort(key=lambda p: order[p.chains[0]])
    return result
