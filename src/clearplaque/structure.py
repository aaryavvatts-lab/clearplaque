"""Load a fibril structure (mmCIF or PDB) into plain Python objects.

Hydrogens, waters, ligands and alternate side-chain positions are removed, so every
structure in the panel is compared on the same footing: heavy atoms of the peptide only.
Residue numbers are the author numbers in the file, which follow the standard
amyloid-beta numbering (Asp1 ... Ala42) for every entry in the panel.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import gemmi
import numpy as np

ONE_LETTER = {
    "ALA": "A", "ARG": "R", "ASN": "N", "ASP": "D", "CYS": "C", "GLN": "Q", "GLU": "E",
    "GLY": "G", "HIS": "H", "ILE": "I", "LEU": "L", "LYS": "K", "MET": "M", "PHE": "F",
    "PRO": "P", "SER": "S", "THR": "T", "TRP": "W", "TYR": "Y", "VAL": "V",
}  # fmt: skip


@dataclass
class Residue:
    num: int
    name: str
    atoms: dict[str, np.ndarray]

    @property
    def letter(self) -> str:
        return ONE_LETTER.get(self.name, "X")


@dataclass
class Chain:
    name: str
    residues: dict[int, Residue] = field(default_factory=dict)

    @property
    def nums(self) -> list[int]:
        return list(self.residues)

    @property
    def sequence(self) -> str:
        return "".join(r.letter for r in self.residues.values())

    def atom(self, num: int, name: str) -> np.ndarray | None:
        res = self.residues.get(num)
        if res is None:
            return None
        return res.atoms.get(name)

    def __len__(self) -> int:
        return len(self.residues)


@dataclass
class Model:
    index: int
    chains: dict[str, Chain]

    @property
    def chain_order(self) -> list[str]:
        return list(self.chains)


@dataclass
class Fibril:
    pdb_id: str
    models: list[Model]

    @property
    def first(self) -> Model:
        return self.models[0]


def load_fibril(path: str | Path, pdb_id: str | None = None) -> Fibril:
    """Read every model of a structure file and keep only peptide heavy atoms."""
    path = Path(path)
    st = gemmi.read_structure(str(path))
    st.setup_entities()
    st.remove_hydrogens()
    st.remove_ligands_and_waters()
    st.remove_alternative_conformations()
    models: list[Model] = []
    for index, gm in enumerate(st):
        chains: dict[str, Chain] = {}
        for gc in gm:
            poly = gc.get_polymer()
            if poly.length() == 0:
                continue
            chain = Chain(gc.name)
            for gr in poly:
                if gr.seqid.icode not in (" ", ""):
                    raise ValueError(f"{path.name}: insertion codes are not expected ({gr})")
                atoms = {a.name: np.array(a.pos.tolist(), dtype=float) for a in gr}
                if gr.seqid.num in chain.residues:
                    raise ValueError(f"{path.name}: residue {gr.seqid.num} repeated in {gc.name}")
                chain.residues[gr.seqid.num] = Residue(gr.seqid.num, gr.name, atoms)
            chain.residues = dict(sorted(chain.residues.items()))
            chains[gc.name] = chain
        if chains:
            models.append(Model(index, chains))
    if not models:
        raise ValueError(f"{path.name}: no peptide chains found")
    return Fibril(pdb_id or st.name, models)
