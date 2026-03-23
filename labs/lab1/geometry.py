from __future__ import annotations

import math

from labs.lab1.models import EPSILON, Triangle, Vector2, Vector3


def add_vectors(a: Vector3, b: Vector3) -> Vector3:
    """Return a + b."""

    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def subtract_vectors(a: Vector3, b: Vector3) -> Vector3:
    """Return a - b."""

    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def scale_vector(v: Vector3, scalar: float) -> Vector3:
    """Return scalar * v."""

    return (v[0] * scalar, v[1] * scalar, v[2] * scalar)


def dot(a: Vector3, b: Vector3) -> float:
    """Return scalar product of two vectors."""

    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a: Vector3, b: Vector3) -> Vector3:
    """Return vector product a x b."""

    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def norm(v: Vector3) -> float:
    """Return Euclidean length."""

    return math.sqrt(dot(v, v))


def normalize(v: Vector3, *, vector_name: str = "vector") -> Vector3:
    """Return normalized vector and raise on near-zero length."""

    length = norm(v)
    if length <= EPSILON:
        raise ValueError(f"{vector_name} has near-zero length and cannot be normalized.")
    return scale_vector(v, 1.0 / length)


def clamp_non_negative(value: float) -> float:
    """Clamp a scalar from below by zero."""

    return max(0.0, value)


def compute_global_point(triangle: Triangle, local_point: Vector2) -> Vector3:
    """Convert local coordinates in the triangle plane to global coordinates.

    The implementation follows the formula
    P_T = P_0 + e_1_hat * x + e_2_hat * y,
    where e_1_hat and e_2_hat are unit vectors along edges P0P1 and P0P2.
    """

    edge_01 = subtract_vectors(triangle.P1, triangle.P0)
    edge_02 = subtract_vectors(triangle.P2, triangle.P0)
    e1_hat = normalize(edge_01, vector_name="triangle edge P1 - P0")
    e2_hat = normalize(edge_02, vector_name="triangle edge P2 - P0")
    x, y = local_point
    return add_vectors(triangle.P0, add_vectors(scale_vector(e1_hat, x), scale_vector(e2_hat, y)))


def compute_triangle_normal(triangle: Triangle) -> Vector3:
    """Compute the unit normal from the ordered triangle vertices.

    The formula intentionally follows the statement:
    N = ((P2 - P0) x (P1 - P0)) / ||(P1 - P0) x (P2 - P0)||.
    """

    edge_01 = subtract_vectors(triangle.P1, triangle.P0)
    edge_02 = subtract_vectors(triangle.P2, triangle.P0)
    numerator = cross(edge_02, edge_01)
    denominator = norm(cross(edge_01, edge_02))
    if denominator <= EPSILON:
        raise ValueError("Triangle is degenerate: its area is zero or near zero.")
    return scale_vector(numerator, 1.0 / denominator)
