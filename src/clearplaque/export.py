"""Run all five projects on every structure and write the results the website reads."""

from __future__ import annotations

import json
from pathlib import Path

import gemmi

from clearplaque.clasp import clasp
from clearplaque.control import control
from clearplaque.fetch import ROOT, STRUCTURES, metadata
from clearplaque.ladder import ladder
from clearplaque.meet import meet
from clearplaque.panel import ANCHOR, BY_ID, IDS
from clearplaque.shape import cross_section, shape, similarity_matrix, view_directions
from clearplaque.structure import Fibril, load_fibril
from clearplaque.summary import summarise

RESULTS = ROOT / "results"
DIGITS = 5  # stored precision; numbers are rounded again only when shown


def _tidy(x):
    if isinstance(x, float):
        return round(x, DIGITS)
    if isinstance(x, dict):
        return {str(k): _tidy(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_tidy(v) for v in x]
    return x


def _write(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(_tidy(data), ensure_ascii=False, indent=1) + "\n")


def web_model(pdb_id: str, out: Path) -> None:
    """Model 1 as a small PDB file (no hydrogens or water) for the 3D viewer."""
    st = gemmi.read_structure(str(STRUCTURES / f"{pdb_id}.cif"))
    st.setup_entities()
    st.remove_hydrogens()
    st.remove_ligands_and_waters()
    st.remove_alternative_conformations()
    while len(st) > 1:
        del st[1]
    st.shorten_chain_names()
    out.parent.mkdir(parents=True, exist_ok=True)
    opts = gemmi.PdbWriteOptions(minimal=True, numbered_ter=False)
    out.write_text(st.make_pdb_string(opts))


def run_one(fibril: Fibril) -> dict:
    entry = BY_ID[fibril.pdb_id]
    return {
        "entry": {
            "pdb_id": entry.pdb_id,
            "group": entry.group,
            "group_label": entry.group_label,
            "peptide": entry.peptide,
            "nickname": entry.nickname,
        },
        "metadata": metadata(fibril.pdb_id),
        "meet": meet(fibril, entry),
        "ladder": ladder(fibril),
        "clasp": clasp(fibril, entry),
        "shape": shape(fibril),
        "control": control(fibril),
    }


def run_all(ids=IDS, out: Path = RESULTS, log=print) -> dict:
    fibrils = {i: load_fibril(STRUCTURES / f"{i}.cif", i) for i in ids}
    results = {}
    for i, f in fibrils.items():
        log(f"  {i}: running the five projects")
        results[i] = run_one(f)
    log("  comparing folds")
    sim = similarity_matrix(fibrils)
    start = ANCHOR if ANCHOR in fibrils else next(iter(fibrils))
    sim["view"] = view_directions(sim, start)
    _write(out / "similarity.json", sim)
    for i, f in fibrils.items():
        # Draw every cross-section from the end that matches its closest relative.
        results[i]["shape"]["view"] = sim["view"][i]
        results[i]["shape"]["cross_section"] = cross_section(f.first, sim["view"][i])
        _write(out / f"{i}.json", results[i])
        web_model(i, out / "structures" / f"{i}.pdb")
    summary = summarise(results, sim)
    _write(out / "summary.json", summary)
    return summary
