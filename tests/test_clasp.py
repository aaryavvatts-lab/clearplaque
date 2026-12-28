import numpy as np
import pytest

from clearplaque.clasp import clasp, find_bridges
from clearplaque.panel import BY_ID, IDS
from clearplaque.structure import Fibril, Model, Residue

from .conftest import requires_structures
from .test_stacks import flat_layer


def _with_charges(chain, z):
    """Put an Asp at residue 3 and a Lys at residue 8 on a synthetic layer."""
    chain.residues[3] = Residue(
        3,
        "ASP",
        {
            **chain.residues[3].atoms,
            "OD1": np.array([10.0, 5.0, z]),
            "OD2": np.array([10.5, 5.5, z]),
        },
    )
    chain.residues[8] = Residue(
        8, "LYS", {**chain.residues[8].atoms, "NZ": np.array([30.0, 5.0, z])}
    )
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


def test_chain_end_without_oxt_still_counts():
    # Some entries leave out the second end oxygen (OXT); the end is still charged.
    a = flat_layer("A", 0.0)
    a.residues[10].atoms["O"] = np.array([0.0, 0.0, 0.2])
    a.residues[1].atoms["N"] = np.array([0.0, 0.0, 3.0])
    bridges = find_bridges(Model(0, {"A": a}), length=10)
    assert [(b.kind, b.relation) for b in bridges] == [("A10 end–A1 start", "within")]


def _two_stacks():
    """Stack A0-A1-A2 and, 10 Å to the side, stack B0-B1-B2."""
    chains = [
        flat_layer(f"{s}{k}", 4.8 * k, y=y) for s, y in (("A", 0.0), ("B", 10.0)) for k in range(3)
    ]
    return Model(0, {c.name: c for c in chains})


def test_far_and_across_are_told_apart():
    m = _two_stacks()
    acid = m.chains["A0"]
    acid.residues[3] = Residue(
        3, "ASP", {**acid.residues[3].atoms, "OD1": np.array([10.0, 3.0, 0.0])}
    )
    far = m.chains["A2"]  # two layers up the same stack
    far.residues[8] = Residue(8, "LYS", {**far.residues[8].atoms, "NZ": np.array([10.0, 3.0, 3.0])})
    side = m.chains["B0"]  # same height, the other stack
    side.residues[6] = Residue(
        6, "LYS", {**side.residues[6].atoms, "NZ": np.array([10.0, 6.5, 0.0])}
    )
    got = sorted((b.kind, b.relation, b.layer_step) for b in find_bridges(m, length=42))
    assert got == [("D3–K6", "across", 0), ("D3–K8", "far", 2)]


def test_shares_and_per_model_means_use_every_model():
    def model(with_bridge):
        a = _with_charges(flat_layer("A", 0.0), 0.0)
        b = _with_charges(flat_layer("B", 4.8), 4.8)
        for c in (a, b):  # keep each layer's own pair apart
            c.residues[8].atoms["NZ"] = np.array([60.0, 5.0, c.atom(1, "CA")[2]])
        b.residues[3].atoms["OD1"] = np.array([90.0, 5.0, 4.8])  # B's acid out of reach
        b.residues[3].atoms["OD2"] = np.array([90.5, 5.5, 4.8])
        if with_bridge:
            b.residues[8].atoms["NZ"] = np.array([10.0, 5.0, 2.8])
        return Model(0, {"A": a, "B": b})

    r = clasp(Fibril("TEST", [model(True), model(False)]), BY_ID["2BEG"])
    assert r["per_model_by_relation"] == {"within": 0.0, "next": 0.5, "far": 0.0, "across": 0.0}
    (t,) = r["bridge_types"]
    assert (t["kind"], t["relation"], t["mean_per_model"], t["models_with_it"]) == (
        "D3–K8",
        "next",
        0.5,
        1,
    )
    assert t["share"] == pytest.approx(0.5)  # half a bridge per model over one layer pair


def test_residue_is_never_paired_with_itself():
    a = flat_layer("A", 0.0)
    a.residues[1] = Residue(
        1, "ASP", {**a.residues[1].atoms, "OD1": a.residues[1].atoms["N"] + np.array([0, 0, 2.0])}
    )
    assert find_bridges(Model(0, {"A": a}), length=10) == []


@requires_structures
def test_2beg_d23_k28_matches_the_post(fibril):
    r = clasp(fibril("2BEG"), BY_ID["2BEG"])["d23_k28"]["model_1"]
    assert [round(x, 1) for x in r["same_molecule"]] == [14.9, 4.2, 3.4, 3.5, 3.7]
    assert [round(x, 1) for x in r["d23_below_k28_above"]] == [2.6, 2.5, 2.5, 2.5]


@requires_structures
def test_2beg_d23_above_k28_below_is_far(fibril):
    r = clasp(fibril("2BEG"), BY_ID["2BEG"])["d23_k28"]
    assert [round(x, 1) for x in r["model_1"]["d23_above_k28_below"]] == [14.9, 7.9, 7.3, 8.0]
    b = r["between_layers"]
    assert (b["best_step"], b["best_share"]) == (1, 1.0)


@requires_structures
def test_2lmn_clasp_reaches_two_layers(fibril):
    # The staggered Abeta40 model pairs D23 with K28 two layers away.
    r = clasp(fibril("2LMN"), BY_ID["2LMN"])
    assert (r["bridge_types"][0]["kind"], r["bridge_types"][0]["relation"]) == ("D23–K28", "far")
    b = r["d23_k28"]["between_layers"]
    assert b["best_step"] == 2
    assert b["best_share"] > 0.8


@requires_structures
@pytest.mark.parametrize("pdb_id", ["7Q4B", "7Q4M", "6SHS"])
def test_brain_fibrils_have_no_d23_k28_between_layers(pdb_id, fibril):
    r = clasp(fibril(pdb_id), BY_ID[pdb_id])
    dk = r["d23_k28"]
    assert dk is None or dk["between_layers"]["best_share"] == 0.0


@requires_structures
def test_ends_without_oxt_are_counted_in_real_files(fibril):
    # 2NAO and 6SHS were deposited without OXT on their last residue.
    kinds = {t["kind"] for t in clasp(fibril("6SHS"), BY_ID["6SHS"])["bridge_types"]}
    assert "V40 end–K28" in kinds
    top = clasp(fibril("2NAO"), BY_ID["2NAO"])["bridge_types"][0]
    assert (top["kind"], top["relation"]) == ("A42 end–K28", "within")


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
    # Every bridge reported for model 1 is labelled by where its partners sit.
    for b in r["model_1_bridges"]:
        same_chain = b["acid_chain"] == b["base_chain"]
        assert (b["relation"] == "within") == same_chain
        if b["relation"] == "next":
            assert abs(b["layer_step"]) == 1
        if b["relation"] == "far":
            assert abs(b["layer_step"]) >= 2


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
