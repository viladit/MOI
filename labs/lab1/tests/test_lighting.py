from __future__ import annotations

import math

import pytest

from labs.lab1.brdf import compute_brdf
from labs.lab1.lighting import compute_light_geometry
from labs.lab1.models import PointLight, SurfaceProperties


def test_cosines_and_illuminance_simple_case() -> None:
    light = PointLight(
        name="L1",
        I0=(100.0, 100.0, 100.0),
        O=(0.0, 0.0, -1.0),
        PL=(0.0, 0.0, 1.0),
    )
    point = (0.0, 0.0, 0.0)
    normal = (0.0, 0.0, -1.0)

    result = compute_light_geometry(light, point, normal)

    assert result["s"] == pytest.approx((0.0, 0.0, -1.0))
    assert result["R2"] == pytest.approx(1.0)
    assert result["cos_alpha"] == pytest.approx(1.0)
    assert result["cos_theta"] == pytest.approx(1.0)
    assert result["I"] == pytest.approx((100.0, 100.0, 100.0))
    assert result["E"] == pytest.approx((100.0, 100.0, 100.0))


def test_brdf_with_diffuse_and_specular_terms() -> None:
    surface = SurfaceProperties(K=(0.7, 0.5, 0.3), kd=0.6, ks=0.4, ke=2.0)
    normal = (0.0, 0.0, -1.0)
    view = (0.0, 0.0, 1.0)
    light_direction = (0.0, 0.0, -2.0)

    result = compute_brdf(surface, normal, view, light_direction)

    assert result["h"] == pytest.approx((0.0, 0.0, -1.0))
    assert result["h_dot_n"] == pytest.approx(1.0)
    assert result["brdf"] == pytest.approx((0.7, 0.5, 0.3))


def test_half_vector_degenerate_falls_back_to_diffuse_only() -> None:
    surface = SurfaceProperties(K=(1.0, 1.0, 1.0), kd=0.6, ks=0.4, ke=10.0)
    normal = (0.0, 0.0, -1.0)
    view = (0.0, 0.0, 1.0)
    light_direction = (0.0, 0.0, -1.0)

    result = compute_brdf(surface, normal, view, light_direction)

    assert result["h"] is None
    assert result["half_vector_degenerate"] is True
    assert result["brdf"] == pytest.approx((0.6, 0.6, 0.6))
