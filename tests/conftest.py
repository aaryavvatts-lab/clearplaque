from functools import cache
from pathlib import Path

import pytest

from clearplaque.structure import load_fibril

ROOT = Path(__file__).resolve().parents[1]
STRUCTURES = ROOT / "data" / "structures"

requires_structures = pytest.mark.skipif(
    not (STRUCTURES / "2BEG.cif").exists(),
    reason="structures not downloaded; run `clearplaque fetch` first",
)


@cache
def _load(pdb_id: str):
    return load_fibril(STRUCTURES / f"{pdb_id}.cif", pdb_id)


@pytest.fixture(scope="session")
def fibril():
    """Load (and cache) a structure from data/structures by its PDB id."""
    return _load
