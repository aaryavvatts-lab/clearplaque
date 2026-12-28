"""Small, dependency-free geometry helpers used by every project."""

from __future__ import annotations

import math

import numpy as np


def distance(a: np.ndarray, b: np.ndarray) -> float:
    """Straight-line distance between two points, in the units of the input (Å here)."""
    return float(np.linalg.norm(np.asarray(a, dtype=float) - np.asarray(b, dtype=float)))


def unit(v: np.ndarray) -> np.ndarray:
    """Return ``v`` scaled to length 1."""
    v = np.asarray(v, dtype=float)
    n = np.linalg.norm(v)
    if n == 0.0:
        raise ValueError("cannot normalise a zero-length vector")
    return v / n


def dihedral(p0: np.ndarray, p1: np.ndarray, p2: np.ndarray, p3: np.ndarray) -> float:
    """Torsion angle p0-p1-p2-p3 in degrees, in (-180, 180], IUPAC sign convention.

    This is the angle used for the backbone phi and psi angles.
    """
    b0 = np.asarray(p0, float) - np.asarray(p1, float)
    b1 = np.asarray(p2, float) - np.asarray(p1, float)
    b2 = np.asarray(p3, float) - np.asarray(p2, float)
    b1 = unit(b1)
    v = b0 - np.dot(b0, b1) * b1
    w = b2 - np.dot(b2, b1) * b1
    x = np.dot(v, w)
    y = np.dot(np.cross(b1, v), w)
    return math.degrees(math.atan2(y, x))


def kabsch_transform(a: np.ndarray, b: np.ndarray):
    """The best rigid motion of ``b`` onto ``a`` (no mirroring).

    Returns ``move``, a function that applies that motion to any (N, 3) array.
    """
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    if a.shape != b.shape or a.ndim != 2 or a.shape[1] != 3:
        raise ValueError("kabsch needs two (N, 3) arrays of the same shape")
    a0, b0 = a.mean(axis=0), b.mean(axis=0)
    h = (b - b0).T @ (a - a0)
    u, _, vt = np.linalg.svd(h)
    d = np.sign(np.linalg.det(vt.T @ u.T))
    rot = vt.T @ np.diag([1.0, 1.0, d]) @ u.T

    def move(x: np.ndarray) -> np.ndarray:
        return (np.asarray(x, dtype=float) - b0) @ rot.T + a0

    return move


def kabsch_fit(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """``b`` moved onto ``a`` by the best rigid rotation and shift (no mirroring)."""
    return kabsch_transform(a, b)(b)


def kabsch_rmsd(a: np.ndarray, b: np.ndarray) -> float:
    """Root-mean-square deviation after the best rigid rotation and shift of ``b`` onto ``a``.

    Only rotations are allowed, never reflections. Note that a nearly flat set of points
    (one fibril layer's Calpha atoms, say) can be flipped over by a rotation, so for flat
    input this cannot tell a shape from its mirror image; add out-of-plane atoms for that.
    """
    a = np.asarray(a, dtype=float)
    diff = a - kabsch_fit(a, b)
    return float(np.sqrt((diff**2).sum() / len(a)))


def perpendicular_basis(axis: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Two unit vectors at right angles to each other and to ``axis``."""
    axis = unit(axis)
    helper = np.array([1.0, 0.0, 0.0]) if abs(axis[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
    e1 = unit(np.cross(axis, helper))
    e2 = np.cross(axis, e1)
    return e1, e2
