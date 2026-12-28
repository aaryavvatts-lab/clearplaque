import math

import numpy as np
import pytest

from clearplaque.ladder import ca_spacings, fibril_axis, hbond_lengths, ladder, rises
from clearplaque.panel import IDS
from clearplaque.stacks import Protofilament, find_protofilaments
from clearplaque.structure import Chain, Model, Residue

from .conftest import requires_structures
from .test_stacks import flat_layer


def three_layers() -> Model:
    chains = [flat_layer(n, z) for n, z in (("A", 0.0), ("B", 4.8), ("C", 9.6))]
    return Model(0, {c.name: c for c in chains})


def test_synthetic_ladder_spacing_is_exact():
    m = three_layers()
    pairs = ca_spacings(m, find_protofilaments(m))
    values = [d for p in pairs for d in p["distances"].values()]
    assert len(values) == 20
    assert all(v == pytest.approx(4.8) for v in values)


def test_synthetic_hbond_lengths():
    m = three_layers()
    pairs = hbond_lengths(m, find_protofilaments(m))
    values = [d for p in pairs for d in p["distances"].values()]
    assert len(values) == 18  # residue 1 has no residue 0 to bond to
    assert all(v == pytest.approx(2.9, abs=1e-9) for v in values)


def test_synthetic_rise_along_axis():
    m = three_layers()
    r = rises(m, find_protofilaments(m))
    assert r == pytest.approx([4.8, 4.8])


def twisted_pair(layers=6, twist_deg=3.0, rise=4.8, offset=15.0):
    """Two stacks winding round the z axis, the second turned 180 degrees from the first.

    Each layer is a straight strand lying 15 Å or more off the axis; every layer turns
    by ``twist_deg`` and climbs ``rise``. So every residue climbs exactly ``rise`` along
    the true axis while its Calpha step is longer, and each stack's own path leans.
    """
    chains = {}
    for s, extra in (("P", 0.0), ("Q", 180.0)):
        for k in range(layers):
            t = math.radians(twist_deg * k + extra)
            rot = np.array(
                [[math.cos(t), -math.sin(t), 0], [math.sin(t), math.cos(t), 0], [0, 0, 1]]
            )
            res = {}
            for i in range(1, 11):
                ca = rot @ np.array([offset + 3.4 * i, 0.0, 0.0]) + np.array([0, 0, rise * k])
                res[i] = Residue(i, "ALA", {"CA": ca})
            chains[f"{s}{k}"] = Chain(f"{s}{k}", res)
    pfs = [Protofilament(tuple(f"{s}{k}" for k in range(layers))) for s in "PQ"]
    return Model(0, chains), pfs


def test_rise_follows_the_fibril_axis_not_one_stack():
    m, pfs = twisted_pair()
    assert fibril_axis(m, pfs) == pytest.approx([0.0, 0.0, 1.0], abs=1e-9)
    assert rises(m, pfs) == pytest.approx([4.8] * 10, abs=1e-9)
    spacing = [d for p in ca_spacings(m, pfs) for d in p["distances"].values()]
    assert min(spacing) > 4.8  # the twist makes every Calpha step a little longer


def test_axis_ignores_which_way_a_stack_is_listed():
    m, pfs = twisted_pair()
    flipped = [pfs[0], Protofilament(tuple(reversed(pfs[1].chains)))]
    assert rises(m, flipped) == pytest.approx([4.8] * 10, abs=1e-9)


@requires_structures
def test_2beg_model_1_matches_the_post(fibril):
    r = ladder(fibril("2BEG"))
    m1 = r["model_1"]
    assert round(m1["mean"], 2) == 4.66
    assert round(m1["sd"], 2) == 0.22
    assert m1["n"] == 4 * 26


@requires_structures
def test_2beg_all_ten_models(fibril):
    r = ladder(fibril("2BEG"))
    ens = r["ensemble"]
    assert ens["models"] == 10
    # The ten models really differ, so each one was measured.
    assert ens["min_model_mean"] == pytest.approx(4.634, abs=0.002)
    assert ens["max_model_mean"] == pytest.approx(4.708, abs=0.002)
    assert ens["pooled"]["n"] == sum(m["n"] for m in r["per_model"]) == 1040


@requires_structures
@pytest.mark.parametrize("pdb_id", IDS)
def test_every_fibril_has_a_ladder(pdb_id, fibril):
    r = ladder(fibril(pdb_id))
    m1 = r["model_1"]
    pooled = r["ensemble"]["pooled"]
    # Loops and loose ends peel away in some models, so compare medians, not means.
    assert 4.6 < pooled["median"] < 5.2, pdb_id
    assert r["ensemble"]["pooled_in_ladder_fraction"] >= 0.6, pdb_id
    assert m1["hbond_median"] < 3.8, pdb_id
    # Each residue's climb along the axis is part of its Calpha step, so for every pair of
    # layers the median climb cannot beat the median step.
    m = fibril(pdb_id).first
    pfs = find_protofilaments(m)
    step_medians = [float(np.median(list(p["distances"].values()))) for p in ca_spacings(m, pfs)]
    assert 4.5 < m1["rise_mean"] <= float(np.mean(step_medians)) + 1e-9, pdb_id
    # The profile covers every residue that sits in two neighbouring layers.
    assert len(r["profile"]) >= 20
