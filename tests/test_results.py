"""The exported results, read the way the website reads them, must show the post's numbers."""

import json
from pathlib import Path

import pytest

RESULTS = Path(__file__).resolve().parents[1] / "results"
requires_results = pytest.mark.skipif(
    not (RESULTS / "2BEG.json").exists(), reason="run `clearplaque run` first"
)


@requires_results
def test_2beg_numbers_display_like_the_post():
    r = json.loads((RESULTS / "2BEG.json").read_text())
    m1 = r["ladder"]["model_1"]
    assert f"{m1['mean']:.2f} ± {m1['sd']:.2f}" == "4.66 ± 0.22"
    mm = r["control"]["model_1"]["mismatched"]
    assert f"{mm['mismatched_mean']:.1f}" == "17.3"
    assert f"{mm['matched_mean']:.2f}" == "4.66"
    dk = r["clasp"]["d23_k28"]["model_1"]
    assert [f"{x:.1f}" for x in dk["same_molecule"]] == ["14.9", "4.2", "3.4", "3.5", "3.7"]
    assert [f"{x:.1f}" for x in dk["d23_below_k28_above"]] == ["2.6", "2.5", "2.5", "2.5"]
    sh = r["shape"]
    assert (sh["middle_chain_beta"], sh["middle_chain_angles"]) == (19, 24)
    meet = r["meet"]
    assert (meet["molecules"], meet["residues_per_molecule"], meet["hydrophobic"]) == (5, 26, 16)


@requires_results
def test_summary_agrees_with_per_structure_files():
    s = json.loads((RESULTS / "summary.json").read_text())
    for row in s["rows"]:
        r = json.loads((RESULTS / f"{row['pdb_id']}.json").read_text())
        assert row["spacing_median"] == r["ladder"]["ensemble"]["pooled"]["median"]
        assert row["in_register"] == (r["control"]["verdict"] == "in register")


@requires_results
@pytest.mark.parametrize("pdb_id", ["2BEG", "6SHS", "2LMN"])
def test_exported_results_are_up_to_date(pdb_id):
    # Recompute from the structure file and compare with what the website reads, so a
    # code change without a fresh `clearplaque run` fails here.
    from clearplaque.export import _tidy, run_one
    from clearplaque.structure import load_fibril

    from .conftest import STRUCTURES

    if not (STRUCTURES / f"{pdb_id}.cif").exists():
        pytest.skip("structures not downloaded")
    fresh = json.loads(
        json.dumps(_tidy(run_one(load_fibril(STRUCTURES / f"{pdb_id}.cif", pdb_id))))
    )
    stored = json.loads((RESULTS / f"{pdb_id}.json").read_text())
    for project in ("meet", "ladder", "clasp", "control"):
        assert fresh[project] == stored[project], (pdb_id, project)
    # The drawing direction is set across the whole panel, so leave it out here.
    for key in ("beta_box_fraction", "dssp_strand_fraction", "middle_chain_beta", "fold_contacts"):
        assert fresh["shape"][key] == stored["shape"][key], (pdb_id, key)
