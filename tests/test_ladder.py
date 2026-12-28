import pytest

from clearplaque.ladder import ca_spacings, hbond_lengths, ladder, rises
from clearplaque.panel import IDS
from clearplaque.stacks import find_protofilaments
from clearplaque.structure import Model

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
    assert 4.5 < ens["min_model_mean"] <= ens["mean_of_model_means"] <= ens["max_model_mean"] < 4.9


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
    # The rise along the axis can never be longer than the typical spacing itself.
    assert 4.5 < m1["rise_mean"] <= m1["median"] + 0.05, pdb_id
    # The profile covers every residue that sits in two neighbouring layers.
    assert len(r["profile"]) >= 20
