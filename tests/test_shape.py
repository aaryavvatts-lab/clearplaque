import math

import numpy as np
import pytest

from clearplaque.panel import IDS
from clearplaque.shape import (
    cross_section,
    fold_contacts,
    fold_similarity,
    in_beta_box,
    phi_psi,
    shape,
)
from clearplaque.stacks import find_protofilaments
from clearplaque.structure import Chain, Model, Residue

from .conftest import requires_structures
from .test_stacks import flat_layer


def test_beta_box_edges():
    assert in_beta_box(-120, 130)
    assert in_beta_box(-60, -170)
    assert not in_beta_box(-60, -45)  # alpha helix
    assert not in_beta_box(60, 45)  # left-handed region
    assert not in_beta_box(-40, 130)  # phi just outside
    assert in_beta_box(-45, 90)  # box edges are included


def ideal_strand(n=8, phi=-120.0, psi=130.0) -> Chain:
    """Build backbone atoms for a chain with fixed phi and psi (omega = 180)."""
    bond = {"N-CA": 1.458, "CA-C": 1.525, "C-N": 1.329}
    angle = {"N-CA-C": 111.2, "CA-C-N": 116.2, "C-N-CA": 121.7}

    def place(a, b, c, length, ang, tor):
        ang, tor = math.radians(ang), math.radians(tor)
        bc = c - b
        bc /= np.linalg.norm(bc)
        nrm = np.cross(b - a, bc)
        nrm /= np.linalg.norm(nrm)
        m = np.array([bc, np.cross(nrm, bc), nrm]).T
        d = np.array([-length * math.cos(ang), length * math.sin(ang) * math.cos(tor),
                      length * math.sin(ang) * math.sin(tor)])
        return c + m @ d

    atoms = [np.array([0.0, 1.4, 0.0]), np.array([0.0, 0.0, 0.0]), np.array([1.5, 0.0, 0.0])]
    seq = []  # (N, CA, C) per residue
    n_at, ca, c = atoms
    seq.append((n_at, ca, c))
    for _ in range(n - 1):
        n_new = place(n_at, ca, c, bond["C-N"], angle["CA-C-N"], psi)
        ca_new = place(ca, c, n_new, bond["N-CA"], angle["C-N-CA"], 180.0)
        c_new = place(c, n_new, ca_new, bond["CA-C"], angle["N-CA-C"], phi)
        n_at, ca, c = n_new, ca_new, c_new
        seq.append((n_at, ca, c))
    chain = Chain("A")
    for i, (a, b, d) in enumerate(seq, start=1):
        chain.residues[i] = Residue(i, "ALA", {"N": a, "CA": b, "C": d,
                                                "O": d + np.array([0.0, 0.0, 1.23])})
    return chain


def test_phi_psi_recovers_built_angles():
    got = phi_psi(ideal_strand(phi=-120.0, psi=130.0))
    assert len(got) == 6  # the two end residues have no phi or no psi
    for phi, psi in got.values():
        assert phi == pytest.approx(-120.0, abs=1e-6)
        assert psi == pytest.approx(130.0, abs=1e-6)


def _stack(*zs, y=0.0):
    names = "ABCDEFG"
    return Model(0, {names[k]: flat_layer(names[k], z, y=y) for k, z in enumerate(zs)})


def test_straight_strand_has_no_fold_contacts():
    m = _stack(0.0, 4.8, 9.6)  # residues 3.4 Å apart along x; 3 apart is already 10 Å
    pf = find_protofilaments(m)[0]
    assert fold_contacts(m, pf) == set()


def test_hairpin_contact_is_found_across_layers():
    # Bend residue 10 of every layer back so it sits 3.5 Å from residue 2 of the layer
    # above: a staggered contact that a single layer alone would miss.
    m = _stack(0.0, 4.8, 9.6)
    for c in m.chains.values():
        z = c.atom(1, "CA")[2]
        c.residues[10].atoms = {k: np.array([6.8, 0.0, z + 4.8 + 3.5]) for k in ("N", "CA")}
    pf = find_protofilaments(m)[0]
    assert (2, 10) in fold_contacts(m, pf)


def test_identical_folds_are_identical():
    m = _stack(0.0, 4.8, 9.6)
    r = fold_similarity(m, m)
    assert r["rmsd"] == pytest.approx(0.0, abs=1e-9)


def test_cross_section_is_centred():
    m = Model(0, {c.name: c for c in (flat_layer("A", 0.0), flat_layer("B", 4.8),
                                       flat_layer("C", 9.6))})
    xs = cross_section(m)
    pts = np.array(xs[0]["xy"])
    assert xs[0]["chain"] == "B"
    assert np.allclose(pts.mean(axis=0), 0.0, atol=0.01)


@requires_structures
def test_2beg_matches_the_post(fibril):
    r = shape(fibril("2BEG"))
    assert r["middle_chain"] == "C"
    assert (r["middle_chain_beta"], r["middle_chain_angles"]) == (19, 24)


@requires_structures
@pytest.mark.parametrize("pdb_id", IDS)
def test_every_fibril_is_mostly_strand(pdb_id, fibril):
    r = shape(fibril(pdb_id))
    # Backbone angles are strand-like in every structure.
    assert r["beta_box_fraction"] > 0.55, pdb_id
    # DSSP also needs good hydrogen-bond geometry, so it reads lower in stretched models.
    assert 0.1 < r["dssp_strand_fraction"] <= r["beta_box_fraction"], pdb_id
    assert all(len(layer["xy"]) == len(layer["residues"]) for layer in r["cross_section"])


@requires_structures
def test_dssp_follows_hydrogen_bond_quality(fibril):
    # Across the panel, structures whose layer-to-layer hydrogen bonds are tighter should
    # get more DSSP strand. A rank correlation keeps this free of any one threshold.
    from clearplaque.ladder import ladder

    hb, ss = [], []
    for pid in IDS:
        f = fibril(pid)
        hb.append(ladder(f)["model_1"]["hbond_fraction_under_3_5"])
        ss.append(shape(f)["dssp_strand_fraction"])
    rank = lambda v: np.argsort(np.argsort(v))  # noqa: E731
    rho = np.corrcoef(rank(hb), rank(ss))[0, 1]
    assert rho > 0.5, rho


@requires_structures
def test_brain_type_i_and_ii_are_closer_to_each_other_than_to_2beg(fibril):
    # Yang et al. 2022 describe type I and type II as two related S-shaped folds.
    i_ii = fold_similarity(fibril("7Q4B").first, fibril("7Q4M").first)
    i_beg = fold_similarity(fibril("7Q4B").first, fibril("2BEG").first)
    assert i_ii["contact_overlap"] > i_beg["contact_overlap"]
    assert i_ii["rmsd"] < i_beg["rmsd"]


@requires_structures
def test_lab_s_shapes_share_a_fold(fibril):
    # 2MXU, 5KK3 and 2NAO are all lab-grown S-shaped Abeta42 folds.
    for a, b in (("2MXU", "5KK3"), ("5KK3", "2NAO"), ("2MXU", "2NAO")):
        assert fold_similarity(fibril(a).first, fibril(b).first)["contact_overlap"] > 0.4
