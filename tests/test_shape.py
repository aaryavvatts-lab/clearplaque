import math

import numpy as np
import pytest

from clearplaque.panel import IDS
from clearplaque.shape import (
    cross_section,
    fold_contacts,
    fold_rmsd,
    fold_similarity,
    in_beta_box,
    phi_psi,
    shape,
    similarity_matrix,
    view_directions,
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
        d = np.array(
            [
                -length * math.cos(ang),
                length * math.sin(ang) * math.cos(tor),
                length * math.sin(ang) * math.sin(tor),
            ]
        )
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
        chain.residues[i] = Residue(
            i, "ALA", {"N": a, "CA": b, "C": d, "O": d + np.array([0.0, 0.0, 1.23])}
        )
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
    m = Model(
        0, {c.name: c for c in (flat_layer("A", 0.0), flat_layer("B", 4.8), flat_layer("C", 9.6))}
    )
    xs = cross_section(m)
    pts = np.array(xs[0]["xy"])
    assert xs[0]["chain"] == "B"
    assert np.allclose(pts.mean(axis=0), 0.0, atol=0.01)


def bent_stack(layers=3, mirror=False, reverse=False):
    """Layers whose strand turns a corner, with a Cbeta on every residue.

    Each Cbeta leans 0.8 Å up the stack, so the stack is chiral: its mirror image cannot
    be rotated back onto it. ``reverse`` lists the same chains in the opposite order.
    """
    path = [(3.4 * i, 0.0) for i in range(6)] + [(17.0, 3.4 * i) for i in range(1, 7)]
    chains = []
    for k in range(layers):
        res = {}
        for i, (x, y) in enumerate(path, start=1):
            side = 1.3 if i % 2 else -1.3
            ca = np.array([x, y, 4.8 * k])
            off = np.array([0.0, side, 0.8]) if i <= 6 else np.array([side, 0.0, 0.8])
            atoms = {"CA": ca, "CB": ca + off}
            if mirror:
                atoms = {n: v * np.array([-1.0, 1.0, 1.0]) for n, v in atoms.items()}
            res[i] = Residue(i, "ALA", atoms)
        chains.append(Chain("ABCDE"[k], res))
    if reverse:
        chains = chains[::-1]
    return Model(0, {c.name: c for c in chains})


def _ladder_pfs(m):
    from clearplaque.stacks import Protofilament

    return [Protofilament(tuple(m.chains))]


def test_fold_rmsd_sees_a_mirror_image(monkeypatch):
    import clearplaque.shape as sh

    monkeypatch.setattr(sh, "find_protofilaments", _ladder_pfs)
    monkeypatch.setattr("clearplaque.ladder.find_protofilaments", _ladder_pfs, raising=False)
    same, _ = fold_rmsd(bent_stack(), bent_stack())
    mirrored, _ = fold_rmsd(bent_stack(), bent_stack(mirror=True))
    assert same == pytest.approx(0.0, abs=1e-9)
    assert mirrored > 0.5


def test_fold_rmsd_reports_a_reversed_stack(monkeypatch):
    import clearplaque.shape as sh

    monkeypatch.setattr(sh, "find_protofilaments", _ladder_pfs)
    rmsd, direction = fold_rmsd(bent_stack(), bent_stack(reverse=True))
    assert rmsd == pytest.approx(0.0, abs=1e-9)
    assert direction == -1


def test_cross_section_does_not_depend_on_chain_order(monkeypatch):
    import clearplaque.shape as sh

    monkeypatch.setattr(sh, "find_protofilaments", _ladder_pfs)
    a = cross_section(bent_stack(), 1)
    b = cross_section(bent_stack(reverse=True), -1)
    assert np.allclose(np.array(a[0]["xy"]), np.array(b[0]["xy"]), atol=1e-9)


def test_view_directions_follow_the_closest_relative():
    sim = {
        "ids": ["X", "Y", "Z"],
        "pairs": {
            "X|Y": {"rmsd": 1.0, "direction": -1},
            "X|Z": {"rmsd": 9.0, "direction": 1},
            "Y|Z": {"rmsd": 2.0, "direction": -1},
        },
    }
    # Y joins through X (flipped); Z joins through Y (flipped again).
    assert view_directions(sim, "X") == {"X": 1, "Y": -1, "Z": 1}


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
    # DSSP is scored on the same residues. It also needs good hydrogen-bond geometry, so
    # it can read lower in stretched models, but never wildly apart from the angles.
    assert 0.1 < r["dssp_strand_fraction"] < r["beta_box_fraction"] + 0.1, pdb_id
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


def _procrustes_2d(p, q, mirror=False):
    p = p - p.mean(axis=0)
    q = q - q.mean(axis=0)
    if mirror:
        q = q * np.array([-1.0, 1.0])
    u, _, vt = np.linalg.svd(q.T @ p)
    d = np.sign(np.linalg.det(u @ vt))
    rot = u @ np.diag([1.0, d]) @ vt
    return float(np.sqrt(((p - q @ rot) ** 2).sum(axis=1).mean()))


@requires_structures
def test_matching_folds_are_drawn_the_same_way_round(fibril):
    ids = ("5KK3", "2NAO", "2MXU")
    fibrils = {i: fibril(i) for i in ids}
    view = view_directions(similarity_matrix(fibrils), "5KK3")
    drawn = {}
    for i in ids:
        layer = cross_section(fibrils[i].first, view[i])[0]
        drawn[i] = dict(zip(layer["residues"], map(np.array, layer["xy"]), strict=True))
    for a, b in (("5KK3", "2NAO"), ("5KK3", "2MXU"), ("2MXU", "2NAO")):
        common = sorted(set(drawn[a]) & set(drawn[b]))
        p = np.array([drawn[a][n] for n in common])
        q = np.array([drawn[b][n] for n in common])
        assert _procrustes_2d(p, q) < _procrustes_2d(p, q, mirror=True), (a, b)


@requires_structures
def test_real_fold_is_far_from_its_own_mirror_image(fibril):

    m = fibril("7Q4M").first
    mirror = Model(
        m.index,
        {
            name: Chain(
                name,
                {
                    n: Residue(
                        n, r.name, {k: v * np.array([-1.0, 1.0, 1.0]) for k, v in r.atoms.items()}
                    )
                    for n, r in c.residues.items()
                },
            )
            for name, c in m.chains.items()
        },
    )
    assert fold_rmsd(m, m)[0] == pytest.approx(0.0, abs=1e-6)
    assert fold_rmsd(m, mirror)[0] > 1.0


@requires_structures
def test_lab_s_shapes_share_a_fold(fibril):
    # 2MXU, 5KK3 and 2NAO are all lab-grown S-shaped Abeta42 folds.
    for a, b in (("2MXU", "5KK3"), ("5KK3", "2NAO"), ("2MXU", "2NAO")):
        assert fold_similarity(fibril(a).first, fibril(b).first)["contact_overlap"] > 0.4
