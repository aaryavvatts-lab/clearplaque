import numpy as np
import pytest

from clearplaque.meet import ABETA42, HYDROPHOBIC, meet, residue_spread
from clearplaque.panel import BY_ID, IDS
from clearplaque.structure import Chain, Fibril, Model, Residue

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
        assert r["chain_differences"] == [{"model": 7, "chain": "D", "missing": [42], "extra": []}]
    else:
        assert r["identical_chains"], pdb_id
    assert 0 < r["well_defined_fraction"] <= r["modelled_fraction"] <= 1


# first, last, missing at start, missing at end, residues in the model as a share of the
# peptide, and whether the residue numbers run without gaps (all checked by hand on RCSB).
EXPECTED = {
    "2BEG": (17, 42, 16, 0, 26 / 42),
    "2MXU": (11, 42, 10, 0, 32 / 42),
    "5KK3": (11, 42, 10, 0, 32 / 42),
    "2NAO": (1, 42, 0, 0, 1.0),
    "5OQV": (1, 42, 0, 0, 1.0),
    "2LMN": (9, 40, 8, 0, 32 / 40),
    "7Q4B": (9, 42, 8, 0, 34 / 42),
    "7Q4M": (12, 42, 11, 0, 31 / 42),
    "6SHS": (1, 40, 0, 0, 1.0),
    "8EZE": (1, 42, 0, 0, 1.0),
    "2M4J": (1, 40, 0, 0, 1.0),
}


@requires_structures
@pytest.mark.parametrize("pdb_id", IDS)
def test_residue_range_of_every_entry(pdb_id, fibril):
    r = meet(fibril(pdb_id), BY_ID[pdb_id])
    first, last, miss_start, miss_end, share = EXPECTED[pdb_id]
    assert (r["first_residue"], r["last_residue"]) == (first, last)
    assert (r["missing_start"], r["missing_end"]) == (miss_start, miss_end)
    assert r["modelled_fraction"] == pytest.approx(share)
    assert r["contiguous"] is True


def _toy_fibril(nums, models=1, wobble=0.0):
    out = []
    for m in range(models):
        res = {}
        for i in nums:
            jitter = wobble * m if i <= 3 else 0.0  # only the first residues move
            zigzag = 0.9 * (-1) ** i + 0.02 * i * i  # a strand that is not a straight line
            res[i] = Residue(
                i,
                "ALA",
                {
                    "CA": np.array([3.4 * i, zigzag, jitter]),
                    "N": np.array([3.4 * i - 1.0, 0.0, 0.95]),
                    "O": np.array([3.4 * i + 2.4, 0.0, -0.95]),
                },
            )
        out.append(Model(m, {"A": Chain("A", res)}))
    return Fibril("TEST", out)


def test_gap_in_the_chain_is_reported():
    f = _toy_fibril([1, 2, 3, 5, 6])
    r = meet(f, BY_ID["2BEG"])
    assert r["contiguous"] is False
    assert r["matches_reference_sequence"] is False
    assert r["modelled_fraction"] == pytest.approx(5 / 42)


def test_single_model_has_no_spread():
    assert residue_spread(_toy_fibril(range(1, 13))) is None


def test_spread_picks_out_the_loose_end():
    spread = residue_spread(_toy_fibril(range(1, 21), models=4, wobble=3.0))
    assert max(spread[n] for n in range(4, 21)) < 0.5
    assert min(spread[n] for n in (1, 2, 3)) > 2.0


@requires_structures
def test_nmr_loose_ends_are_not_well_defined(fibril):
    # 2NAO puts residues 1-42 in its models, but the first dozen splay apart between them.
    r = meet(fibril("2NAO"), BY_ID["2NAO"])
    assert r["first_residue"] == 1
    assert r["well_defined_first"] > 10
    assert r["residue_spread"][1] > 5.0
    # Cryo-EM models have one model, so every residue in it counts as placed.
    r = meet(fibril("6SHS"), BY_ID["6SHS"])
    assert r["residue_spread"] is None
    assert (r["well_defined_first"], r["well_defined_last"]) == (1, 40)


@requires_structures
def test_patient_brain_type_i_layout(fibril):
    r = meet(fibril("7Q4B"), BY_ID["7Q4B"])
    assert r["protofilaments"] == 2
    assert (r["first_residue"], r["last_residue"]) == (9, 42)
