import numpy as np
import pytest

from clearplaque.control import (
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
        res[i] = Residue(i, "ALA", {
            "N": np.array([x - 1.2, 0.0, z + 0.95]),
            "CA": np.array([x, 0.0, z]),
            "C": np.array([x + 1.2, 0.0, z]),
            "O": np.array([x + 2.4, 0.0, z - 0.95]),
        })
    return Chain(name, res)


def stack(shifts, rise=4.8):
    names = "ABCDEFG"
    return Model(0, {names[k]: strand_layer(names[k], k * rise, s) for k, s in enumerate(shifts)})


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
