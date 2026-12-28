import pytest

from clearplaque.meet import ABETA42, HYDROPHOBIC, meet
from clearplaque.panel import BY_ID, IDS

from .conftest import requires_structures


def test_reference_sequence_is_amyloid_beta_42():
    assert len(ABETA42) == 42
    assert ABETA42.startswith("DAEFRHDSGY")
    assert ABETA42[16] == "L"  # Leu17
    assert ABETA42[22] == "D"  # Asp23
    assert ABETA42[27] == "K"  # Lys28
    assert ABETA42.endswith("GGVVIA")


def test_hydrophobic_set_matches_the_post():
    assert set(HYDROPHOBIC) == set("AVILMFWC")


@requires_structures
def test_2beg_matches_the_post(fibril):
    r = meet(fibril("2BEG"), BY_ID["2BEG"])
    assert r["molecules"] == 5
    assert r["residues_per_molecule"] == 26
    assert (r["first_residue"], r["last_residue"]) == (17, 42)
    assert r["sequence"] == "LVFFAEDVGSNKGAIIGLMVGGVVIA"
    assert r["hydrophobic"] == 16
    assert r["models"] == 10
    assert r["protofilaments"] == 1
    assert r["layers_per_protofilament"] == [5]
    assert r["missing_start"] == 16  # residues 1-16 are not in the model


@requires_structures
@pytest.mark.parametrize("pdb_id", IDS)
def test_every_chain_is_real_amyloid_beta(pdb_id, fibril):
    r = meet(fibril(pdb_id), BY_ID[pdb_id])
    assert r["matches_reference_sequence"], pdb_id
    if pdb_id == "8EZE":
        # The deposited file leaves Ala42 off chain D in model 7 only.
        assert r["chain_differences"] == [
            {"model": 7, "chain": "D", "missing": [42], "extra": []}
        ]
    else:
        assert r["identical_chains"], pdb_id
    assert 0 < r["ordered_fraction"] <= 1


@requires_structures
def test_patient_brain_type_i_layout(fibril):
    r = meet(fibril("7Q4B"), BY_ID["7Q4B"])
    assert r["protofilaments"] == 2
    assert (r["first_residue"], r["last_residue"]) == (9, 42)
