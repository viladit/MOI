from __future__ import annotations

from dataclasses import dataclass

Vector2 = tuple[float, float]
Vector3 = tuple[float, float, float]
RGB = tuple[float, float, float]

EPSILON = 1e-9


@dataclass(frozen=True)
class Triangle:
    """Triangle vertices in global coordinates."""

    P0: Vector3
    P1: Vector3
    P2: Vector3


@dataclass(frozen=True)
class PointLight:
    """Point light with directional emission pattern."""

    name: str
    I0: RGB
    O: Vector3
    PL: Vector3


@dataclass(frozen=True)
class SurfaceProperties:
    """Surface color and BRDF coefficients."""

    K: RGB
    kd: float
    ks: float
    ke: float


@dataclass(frozen=True)
class ViewDirection:
    """Normalized view direction."""

    V: Vector3


@dataclass(frozen=True)
class SceneInput:
    """Complete input model loaded from JSON."""

    triangle: Triangle
    lights: tuple[PointLight, ...]
    surface: SurfaceProperties
    view: ViewDirection
    points_local: tuple[Vector2, ...]


@dataclass(frozen=True)
class LightComputation:
    """All intermediate values for one light and one point."""

    name: str
    s: Vector3
    R2: float
    cos_alpha: float
    cos_alpha_clamped: float
    cos_theta: float
    cos_theta_clamped: float
    I: RGB
    E: RGB
    h: Vector3 | None
    h_dot_n: float
    h_dot_n_clamped: float
    brdf: RGB
    luminance_contribution: RGB
    distance_too_small: bool
    half_vector_degenerate: bool


@dataclass(frozen=True)
class PointComputation:
    """Computed values for one local point on the triangle plane."""

    point_id: int
    local_point: Vector2
    global_point: Vector3
    lights: tuple[LightComputation, ...]
    L: RGB


@dataclass(frozen=True)
class SceneResult:
    """Full computation result for the scene."""

    normal: Vector3
    points: tuple[PointComputation, ...]

