import numpy as np
import pytest

from clearplaque.clasp import clasp, find_bridges
from clearplaque.panel import BY_ID, IDS
from clearplaque.structure import Model, Residue

from .conftest import requires_structures
from .test_stacks import flat_layer


def _with_charges(chain, z):
    """Put an Asp at residue 3 and a Lys at residue 8 on a synthetic layer."""
    chain.residues[3] = Residue(3, "ASP", {**chain.residues[3].atoms,
                                           "OD1": np.array([10.0, 5.0, z]),
                                           "OD2": np.array([10.5, 5.5, z])})
    chain.residues[8] = Residue(8, "LYS", {**chain.residues[8].atoms,
                                           "NZ": np.array([30.0, 5.0, z])})
    return chain


def test_bridge_inside_one_molecule():
    a = flat_layer("A", 0.0)
    a = _with_charges(a, 0.0)
    a.residues[8].atoms["NZ"] = np.array([10.0, 5.0, 3.0])  # 3 Å above OD1, same molecule
    bridges = find_bridges(Model(0, {"A": a}), length=42)
    assert [(b.kind, b.relation) for b in bridges] == [("D3–K8", "within")]
    assert bridges[0].distance == pytest.approx(3.0)


def test_bridge_to_next_layer_and_nothing_else():
    a = _with_charges(flat_layer("A", 0.0), 0.0)
    b = _with_charges(flat_layer("B", 4.8), 4.8)
    b.residues[3].atoms["OD1"] = np.array([60.0, 5.0, 4.8])  # move B's own acid far away
    b.residues[3].atoms["OD2"] = np.array([60.5, 5.5, 4.8])
    b.residues[8].atoms["NZ"] = np.array([10.0, 5.0, 2.8])  # 2.8 Å above A's OD1
    bridges = find_bridges(Model(0, {"A": a, "B": b}), length=42)
    assert [(b.kind, b.relation, b.layer_step) for b in bridges] == [("D3–K8", "next", 1)]


def test_chain_ends_count_only_when_real():
    a = flat_layer("A", 0.0)
    # Residue 10 is the last residue here but not residue 42, so its end is not charged.
    a.residues[10].atoms["OXT"] = np.array([0.0, 0.0, 0.0])
    a.residues[1].atoms["N"] = np.array([0.0, 0.0, 3.0])
    bridges = find_bridges(Model(0, {"A": a}), length=42)
    assert bridges == []
    bridges = find_bridges(Model(0, {"A": a}), length=10)
    assert [(b.kind, b.relation) for b in bridges] == [("A10 end–A1 start", "within")]


def test_residue_is_never_paired_with_itself():
    a = flat_layer("A", 0.0)
    a.residues[1] = Residue(1, "ASP", {**a.residues[1].atoms,
                                       "OD1": a.residues[1].atoms["N"] + np.array([0, 0, 2.0])})
    assert find_bridges(Model(0, {"A": a}), length=10) == []


@requires_structures
def test_2beg_d23_k28_matches_the_post(fibril):
    r = clasp(fibril("2BEG"), BY_ID["2BEG"])["d23_k28"]["model_1"]
    assert [round(x, 1) for x in r["same_molecule"]] == [14.9, 4.2, 3.4, 3.5, 3.7]
    assert [round(x, 1) for x in r["d23_below_k28_above"]] == [2.6, 2.5, 2.5, 2.5]


@requires_structures
def test_2beg_tightest_d23_k28_contact_is_between_layers(fibril):
    r = clasp(fibril("2BEG"), BY_ID["2BEG"])["d23_k28"]["median"]
    assert r["d23_below_k28_above"] < r["same_molecule"]
    assert r["d23_below_k28_above"] < 3.0


@requires_structures
@pytest.mark.parametrize("pdb_id", IDS)
def test_every_bridge_is_inside_the_cutoff(pdb_id, fibril):
    r = clasp(fibril(pdb_id), BY_ID[pdb_id])
    assert all(b["distance"] <= 4.0 for b in r["model_1_bridges"])
    assert all(t["relation"] in ("within", "next", "far", "across") for t in r["bridge_types"])


@requires_structures
def test_8eze_has_k16_a42_bridges_reported_by_its_authors(fibril):
    # Lee et al. 2023 (PNAS) report K16 to A42 salt bridges between subunits in type B fibrils.
    r = clasp(fibril("8EZE"), BY_ID["8EZE"])
    kinds = {(t["kind"], t["relation"]) for t in r["bridge_types"]}
    assert any(k == "A42 end–K16" and rel != "within" for k, rel in kinds), kinds


@requires_structures
@pytest.mark.parametrize("pdb_id", ["2MXU", "5KK3"])
def test_k28_a42_bridge_reported_by_its_authors(pdb_id, fibril):
    # Xiao et al. 2015 (2MXU) and Colvin et al. 2016 (5KK3) both describe Lys28 paired with
    # the C-terminal carboxyl of Ala42.
    r = clasp(fibril(pdb_id), BY_ID[pdb_id])
    top = r["bridge_types"][0]
    assert top["kind"] == "A42 end–K28"
