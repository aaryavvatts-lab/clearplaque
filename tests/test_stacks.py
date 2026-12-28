import numpy as np
import pytest

from clearplaque.stacks import (
    StackError,
    backbone_hbonds,
    find_protofilaments,
)
from clearplaque.structure import Chain, Model, Residue

from .conftest import requires_structures


def flat_layer(name: str, z: float, y: float = 0.0, nums=range(1, 11)) -> Chain:
    """A straight strand lying along x at height z.

    Each N sits 0.95 Å above its CA's height and the C=O of the residue before sits 0.95 Å
    below, so N(i) on one layer is 2.9 Å from O(i-1) on the layer 4.8 Å above it:
    the same pattern a real in-register amyloid stack has.
    """
    chain = Chain(name)
    for i in nums:
        x = 3.4 * i
        chain.residues[i] = Residue(
            i,
            "ALA",
            {
                "N": np.array([x - 1.0, y, z + 0.95]),
                "CA": np.array([x, y, z]),
                "C": np.array([x + 1.0, y, z]),
                "O": np.array([x + 2.4, y, z - 0.95]),  # sits under N of residue i + 1
            },
        )
    return chain


def model_of(*chains: Chain) -> Model:
    return Model(0, {c.name: c for c in chains})


def test_hbonds_between_stacked_layers():
    a, b = flat_layer("A", 0.0), flat_layer("B", 4.8)
    bonds = backbone_hbonds(a, b)
    assert len(bonds) == 9  # residues 2..10 each donate to residue i-1 above
    assert all(h.acceptor_res == h.donor_res - 1 for h in bonds)
    assert all(h.distance == pytest.approx(2.9, abs=0.05) for h in bonds)


def test_no_hbonds_side_by_side():
    a, b = flat_layer("A", 0.0), flat_layer("B", 0.0, y=10.0)
    assert backbone_hbonds(a, b) == []


def test_single_stack_is_ordered_bottom_to_top_from_first_chain():
    # Chains listed out of order in the file; the stack must still come back in order.
    m = model_of(flat_layer("C", 9.6), flat_layer("A", 0.0), flat_layer("B", 4.8))
    pfs = find_protofilaments(m)
    assert [p.chains for p in pfs] == [("C", "B", "A")]
    assert pfs[0].layer_pairs == [("C", "B"), ("B", "A")]


def test_two_protofilaments_are_kept_apart():
    m = model_of(
        flat_layer("A", 0.0),
        flat_layer("X", 0.0, y=12.0),
        flat_layer("B", 4.8),
        flat_layer("Y", 4.8, y=12.0),
        flat_layer("C", 9.6),
    )
    pfs = find_protofilaments(m)
    assert [p.chains for p in pfs] == [("A", "B", "C"), ("X", "Y")]


def test_lone_chain_is_its_own_stack():
    m = model_of(flat_layer("A", 0.0), flat_layer("Q", 0.0, y=30.0))
    assert [p.chains for p in find_protofilaments(m)] == [("A",), ("Q",)]


def test_branching_graph_is_rejected():
    # Three layers all touching the middle one is not a valid stack.
    m = model_of(
        flat_layer("M", 4.8),
        flat_layer("A", 0.0),
        flat_layer("B", 9.6),
        flat_layer("C", 0.0, y=0.4),
    )
    with pytest.raises(StackError):
        find_protofilaments(m)


@requires_structures
@pytest.mark.parametrize(
    "pdb_id, expected",
    [
        ("2BEG", [5]),
        ("2M4J", [3, 3, 3]),
        ("7Q4B", [5, 5]),
        ("7Q4M", [5, 5]),
        ("6SHS", [6, 6]),
        ("2NAO", [3, 3]),
        ("8EZE", [4, 4]),
        ("2MXU", [12]),
    ],
)
def test_real_structures_split_into_expected_stacks(pdb_id, expected, fibril):
    pfs = find_protofilaments(fibril(pdb_id).first)
    assert sorted(len(p) for p in pfs) == sorted(expected)


@requires_structures
def test_2beg_stack_is_a_to_e(fibril):
    pfs = find_protofilaments(fibril("2BEG").first)
    assert pfs[0].chains == ("A", "B", "C", "D", "E")


@requires_structures
@pytest.mark.parametrize("pdb_id", ["2BEG", "5OQV", "2NAO", "5KK3", "2MXU", "2LMN",
                                    "7Q4B", "7Q4M", "8EZE", "6SHS", "2M4J"])
def test_every_model_of_every_structure_splits_cleanly(pdb_id, fibril):
    f = fibril(pdb_id)
    layouts = {tuple(len(p) for p in find_protofilaments(m)) for m in f.models}
    assert len(layouts) == 1, f"{pdb_id}: stack layout changes between models: {layouts}"
