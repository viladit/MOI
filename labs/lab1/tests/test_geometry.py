from __future__ import annotations

import math

import pytest

from labs.lab1.geometry import compute_global_point, compute_triangle_normal, normalize
from labs.lab1.models import Triangle


def test_normalize_vector() -> None:
    result = normalize((3.0, 0.0, 4.0))
    assert result == pytest.approx((0.6, 0.0, 0.8))


def test_compute_global_point() -> None:
    triangle = Triangle(
        P0=(0.0, 0.0, 0.0),
        P1=(4.0, 0.0, 0.0),
        P2=(0.0, 3.0, 0.0),
    )
    point = compute_global_point(triangle, (1.5, 0.5))
    assert point == pytest.approx((1.5, 0.5, 0.0))


def test_compute_triangle_normal_follows_formula() -> None:
    triangle = Triangle(
        P0=(0.0, 0.0, 0.0),
        P1=(4.0, 0.0, 0.0),
        P2=(0.0, 3.0, 0.0),
    )
    normal = compute_triangle_normal(triangle)
    assert normal == pytest.approx((0.0, 0.0, -1.0))
    assert math.isclose(sum(component * component for component in normal), 1.0)


def test_degenerate_triangle_raises() -> None:
    triangle = Triangle(
        P0=(0.0, 0.0, 0.0),
        P1=(1.0, 1.0, 1.0),
        P2=(2.0, 2.0, 2.0),
    )
    with pytest.raises(ValueError, match="degenerate"):
        compute_triangle_normal(triangle)
