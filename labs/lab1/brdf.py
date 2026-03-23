from __future__ import annotations

from labs.lab1.geometry import add_vectors, clamp_non_negative, dot, normalize
from labs.lab1.lighting import scale_rgb
from labs.lab1.models import EPSILON, RGB, SurfaceProperties, Vector3


def safe_power(base: float, exponent: float) -> float:
    """Compute base ** exponent with explicit handling of the singular case.

    The laboratory statement does not forbid negative exponents. When the clamped
    base is zero and exponent is negative, the mathematical value is singular.
    For a stable educational implementation, the specular term is set to zero
    in this case and this behavior is documented in README.
    """

    if base <= EPSILON and exponent < 0.0:
        return 0.0
    return base**exponent


def compute_brdf(
    surface: SurfaceProperties,
    normal: Vector3,
    view: Vector3,
    light_direction: Vector3,
) -> dict[str, object]:
    """Compute BRDF according to the required formula.

    The laboratory formulas define ``v`` as the observation direction used in
    the half-vector ``h = normalize(v + s)``. In the current project input,
    ``V`` is interpreted as the direction from the observer toward the surface.
    Therefore, the physically visible hemisphere for the observer is determined
    by ``-v``. If the observer lies on the back side of the surface, the BRDF
    contribution is suppressed to zero.
    """

    view_dot_n = dot(view, normal)
    observer_visibility = clamp_non_negative(-view_dot_n)

    raw_half_vector = add_vectors(view, light_direction)
    try:
        h = normalize(raw_half_vector, vector_name="half vector h = v + s")
        h_dot_n = dot(h, normal)
        h_dot_n_clamped = clamp_non_negative(h_dot_n)
        specular_term = surface.ks * safe_power(h_dot_n_clamped, surface.ke)
        half_vector_degenerate = False
    except ValueError:
        h = None
        h_dot_n = 0.0
        h_dot_n_clamped = 0.0
        specular_term = 0.0
        half_vector_degenerate = True

    brdf_scalar = observer_visibility * (surface.kd + specular_term)
    brdf = scale_rgb(surface.K, brdf_scalar)
    return {
        "h": h,
        "h_dot_n": h_dot_n,
        "h_dot_n_clamped": h_dot_n_clamped,
        "brdf": brdf,
        "half_vector_degenerate": half_vector_degenerate,
        "observer_visibility": observer_visibility,
    }
