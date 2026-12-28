import numpy as np
import pytest

from clearplaque.control import (
    _model_control,
    control,
    hbond_register,
    mismatched_pairs,
    offset_profile,
)
from clearplaque.panel import PANEL
from clearplaque.stacks import find_protofilaments
from clearplaque.structure import Chain, Model, Residue
from tests.conftest import requires_structures


def strand_layer(name, z, shift=0, nums=range(1, 13)):
    """A straight strand along x (3.4 Å per residue) at height z.

    ``shift`` slides the whole strand along x by that many residues, so layer k with
    shift k puts residue i of one layer over residue i + 1 of the next (out of register).
    """
    res = {}
    for i in nums:
        x = 3.4 * (i + shift)
        res[i] = Residue(
            i,
            "ALA",
            {
                "N": np.array([x - 1.2, 0.0, z + 0.95]),
                "CA": np.array([x, 0.0, z]),
                "C": np.array([x + 1.2, 0.0, z]),
                "O": np.array([x + 2.4, 0.0, z - 0.95]),
            },
        )
    return Chain(name, res)


def stack(shifts, rise=4.8):
    names = "ABCDEFG"
    return Model(0, {names[k]: strand_layer(names[k], k * rise, s) for k, s in enumerate(shifts)})


def pleated_layer(name, z, shift=0, nums=range(1, 15)):
    """Like ``strand_layer``, but residues take turns pointing up and down the stack.

    Odd residues point their N-H and C=O up, even ones down, as in a real parallel sheet,
    so hydrogen bonds run both ways between two layers. ``shift`` must be even to keep
    the up-down pattern lined up.
    """
    res = {}
    for i in nums:
        x = 3.4 * (i + shift)
        up = 1.0 if i % 2 else -1.0
        res[i] = Residue(
            i,
            "ALA",
            {
                "N": np.array([x - 1.2, 0.0, z + 0.95 * up]),
                "CA": np.array([x, 0.0, z]),
                "C": np.array([x + 1.2, 0.0, z]),
                "O": np.array([x + 2.4, 0.0, z + 0.95 * up]),
            },
        )
    return Chain(name, res)


def pleated_stack(shifts, rise=4.8, index=0):
    names = "ABCDEFG"
    return Model(
        index, {names[k]: pleated_layer(names[k], k * rise, s) for k, s in enumerate(shifts)}
    )


def test_pleated_stack_bonds_both_ways_and_reads_zero():
    m = pleated_stack([0, 0, 0])
    reg = hbond_register(m, find_protofilaments(m))
    assert reg["counts"] == {"0": reg["total"]}
    assert reg["total"] >= 20  # bonds point up and down, not just one way


def test_shifted_stack_reads_the_same_shift_both_ways():
    # Each layer slides two residues further along: residue i - 2 of the upper layer sits
    # over residue i of the lower one, so the shift is -2.
    m = pleated_stack([0, 2, 4, 6])
    r = _model_control(m)
    assert r["best_offset"] == -2
    assert r["hbond"]["mode"] == -2
    assert r["hbond"]["share_in_register"] == 0.0
    assert set(r["hbond"]["counts"]) == {"-2"}  # not split into +2 and -2
    assert r["in_register"] is False


def test_out_of_register_fibril_is_not_called_in_register():
    from clearplaque.structure import Fibril

    f = Fibril("TEST", [pleated_stack([0, 2, 4, 6]), pleated_stack([0, 0, 0, 0], index=1)])
    r = control(f)
    assert r["verdict"] == "mixed"
    assert r["models_in_register"] == 1
    assert [p["model"] for p in r["per_model"]] == [1, 2]


def test_single_layer_shift_sign_matches_profile():
    m = stack([0, 1, 2, 3])  # residue i - 1 above sits over residue i below
    r = _model_control(m)
    assert r["best_offset"] == -1
    assert r["hbond"]["mode"] == -1


def test_in_register_stack_has_its_minimum_at_zero():
    m = stack([0, 0, 0, 0])
    prof = offset_profile(m, find_protofilaments(m), max_offset=3)
    assert min(prof, key=lambda p: prof[p]["mean"]) == 0
    assert prof[0]["mean"] == pytest.approx(4.8)
    assert prof[1]["mean"] == pytest.approx(np.hypot(4.8, 3.4))


def test_hbond_register_is_zero_for_in_register_stack():
    m = stack([0, 0, 0, 0])
    reg = hbond_register(m, find_protofilaments(m))
    assert reg["mode"] == 0
    assert reg["share_in_register"] == 1.0


def test_mismatched_pairs_are_far_and_matched_are_close():
    m = stack([0, 0, 0])
    r = mismatched_pairs(m, find_protofilaments(m))
    assert r["matched_mean"] == pytest.approx(4.8)
    assert r["mismatched_mean"] > 3 * r["matched_mean"]


@requires_structures
def test_post_control_reproduces_on_2beg_model_1(fibril):
    m = fibril("2BEG").first
    r = mismatched_pairs(m, find_protofilaments(m))
    assert round(r["mismatched_mean"], 1) == 17.3
    assert round(r["matched_mean"], 2) == 4.66


@requires_structures
@pytest.mark.parametrize("entry", PANEL, ids=lambda e: e.pdb_id)
def test_every_fibril_is_in_register(fibril, entry):
    r = control(fibril(entry.pdb_id))
    assert r["verdict"] == "in register"
    assert r["models_in_register"] == r["models"]
    assert r["model_1"]["best_offset"] == 0
    assert r["model_1"]["hbond"]["mode"] == 0
    # one step out of register is clearly worse than staying in register
    prof = r["model_1"]["profile"]
    assert prof["1"]["median"] - prof["0"]["median"] > 1.0
    assert prof["-1"]["median"] - prof["0"]["median"] > 1.0
