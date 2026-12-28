import math

import numpy as np
import pytest

from clearplaque.geometry import (
    dihedral,
    distance,
    kabsch_rmsd,
    perpendicular_basis,
    unit,
)


def test_distance_simple():
    assert distance(np.array([0.0, 0, 0]), np.array([3.0, 4, 0])) == pytest.approx(5.0)


def test_unit_has_length_one():
    v = unit(np.array([2.0, -3.0, 6.0]))
    assert np.linalg.norm(v) == pytest.approx(1.0)


def test_unit_rejects_zero_vector():
    with pytest.raises(ValueError):
        unit(np.zeros(3))


@pytest.mark.parametrize("angle", [-180.0, -120.0, -60.0, 0.0, 45.0, 90.0, 179.0])
def test_dihedral_recovers_known_angle(angle):
    # Build four points with a known torsion around the x axis.
    p0 = np.array([0.0, 1.0, 0.0])
    p1 = np.array([0.0, 0.0, 0.0])
    p2 = np.array([1.0, 0.0, 0.0])
    a = math.radians(angle)
    p3 = np.array([1.0, math.cos(a), math.sin(a)])
    got = dihedral(p0, p1, p2, p3)
    # -180 and 180 are the same torsion.
    diff = (got - angle + 180.0) % 360.0 - 180.0
    assert abs(diff) < 1e-9


def test_dihedral_sign_convention_matches_iupac():
    # A right-handed (clockwise when viewed down p1->p2) rotation is positive.
    p0 = np.array([0.0, 1.0, 0.0])
    p1 = np.zeros(3)
    p2 = np.array([1.0, 0.0, 0.0])
    p3 = np.array([1.0, 0.0, 1.0])
    assert dihedral(p0, p1, p2, p3) == pytest.approx(90.0)


def test_kabsch_rmsd_is_zero_for_rotated_copy():
    rng = np.random.default_rng(7)
    a = rng.normal(size=(20, 3)) * 5
    theta = 0.7
    rot = np.array(
        [[math.cos(theta), -math.sin(theta), 0], [math.sin(theta), math.cos(theta), 0], [0, 0, 1]]
    )
    b = a @ rot.T + np.array([10.0, -4.0, 2.5])
    assert kabsch_rmsd(a, b) == pytest.approx(0.0, abs=1e-9)


def test_kabsch_rmsd_keeps_a_3d_mirror_image_apart():
    # A mirror image of a 3D shape is not a rotation, so the best rotation cannot remove it.
    rng = np.random.default_rng(3)
    a = rng.normal(size=(30, 3)) * 4
    b = a * np.array([1.0, 1.0, -1.0])
    assert kabsch_rmsd(a, b) > 0.5


def test_kabsch_rmsd_cannot_see_the_mirror_of_a_flat_shape():
    # A flat shape and its mirror image differ only by flipping it over, which is a
    # rotation. This is why fold comparisons add out-of-plane atoms.
    rng = np.random.default_rng(5)
    a = np.c_[rng.normal(size=(30, 2)) * 6, np.zeros(30)]
    b = a * np.array([-1.0, 1.0, 1.0])
    assert kabsch_rmsd(a, b) == pytest.approx(0.0, abs=1e-9)


def test_kabsch_rmsd_known_value():
    # Two points shifted apart symmetrically: best fit leaves 0.5 per point.
    a = np.array([[0.0, 0, 0], [2.0, 0, 0]])
    b = np.array([[0.0, 0, 0], [3.0, 0, 0]])
    assert kabsch_rmsd(a, b) == pytest.approx(0.5)


def test_perpendicular_basis_is_orthonormal():
    axis = unit(np.array([0.3, -0.2, 0.9]))
    e1, e2 = perpendicular_basis(axis)
    for v in (e1, e2):
        assert np.linalg.norm(v) == pytest.approx(1.0)
        assert np.dot(v, axis) == pytest.approx(0.0, abs=1e-12)
    assert np.dot(e1, e2) == pytest.approx(0.0, abs=1e-12)
