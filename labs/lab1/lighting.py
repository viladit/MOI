from __future__ import annotations

import math

from labs.lab1.geometry import clamp_non_negative, dot, scale_vector, subtract_vectors
from labs.lab1.models import EPSILON, PointLight, RGB, Vector3


def multiply_rgb(a: RGB, b: RGB) -> RGB:
    """Return elementwise RGB * RGB."""

    return (a[0] * b[0], a[1] * b[1], a[2] * b[2])


def scale_rgb(rgb: RGB, scalar: float) -> RGB:
    """Return scalar * RGB elementwise."""

    return (rgb[0] * scalar, rgb[1] * scalar, rgb[2] * scalar)


def add_rgb(a: RGB, b: RGB) -> RGB:
    """Return elementwise RGB sum."""

    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def zero_rgb() -> RGB:
    """Return RGB zero vector."""

    return (0.0, 0.0, 0.0)


def compute_light_geometry(
    light: PointLight,
    point: Vector3,
    normal: Vector3,
) -> dict[str, object]:
    """Compute geometric and energetic values for one light at one point."""

    s = subtract_vectors(point, light.PL)
    R2 = dot(s, s)
    if R2 <= EPSILON:
        return {
            "s": s,
            "R2": R2,
            "cos_alpha": 0.0,
            "cos_alpha_clamped": 0.0,
            "cos_theta": 0.0,
            "cos_theta_clamped": 0.0,
            "I": zero_rgb(),
            "E": zero_rgb(),
            "distance_too_small": True,
        }

    distance = math.sqrt(R2)
    cos_alpha = dot(s, normal) / distance
    cos_theta = dot(s, light.O) / distance
    cos_alpha_clamped = clamp_non_negative(cos_alpha)
    cos_theta_clamped = clamp_non_negative(cos_theta)
    I = scale_rgb(light.I0, cos_theta_clamped)
    E = scale_rgb(I, cos_alpha_clamped / R2)
    return {
        "s": s,
        "R2": R2,
        "cos_alpha": cos_alpha,
        "cos_alpha_clamped": cos_alpha_clamped,
        "cos_theta": cos_theta,
        "cos_theta_clamped": cos_theta_clamped,
        "I": I,
        "E": E,
        "distance_too_small": False,
    }


def vector_or_none_to_json(value: Vector3 | None) -> list[float] | None:
    """Convert an optional vector to a JSON-friendly representation."""

    if value is None:
        return None
    return [value[0], value[1], value[2]]
