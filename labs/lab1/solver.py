from __future__ import annotations

import math

from labs.lab1.brdf import compute_brdf
from labs.lab1.geometry import compute_global_point, compute_triangle_normal
from labs.lab1.lighting import add_rgb, compute_light_geometry, multiply_rgb, scale_rgb, zero_rgb
from labs.lab1.models import LightComputation, PointComputation, SceneInput, SceneResult


def solve_scene(scene_input: SceneInput) -> SceneResult:
    """Compute lighting for all requested points."""

    normal = compute_triangle_normal(scene_input.triangle)
    points: list[PointComputation] = []

    for point_id, local_point in enumerate(scene_input.points_local):
        global_point = compute_global_point(scene_input.triangle, local_point)
        lights: list[LightComputation] = []
        total_luminance = zero_rgb()

        for light in scene_input.lights:
            light_data = compute_light_geometry(light, global_point, normal)
            brdf_data = compute_brdf(
                scene_input.surface,
                normal,
                scene_input.view.V,
                light_data["s"],
            )
            luminance_contribution = scale_rgb(
                multiply_rgb(light_data["E"], brdf_data["brdf"]),
                1.0 / math.pi,
            )
            total_luminance = add_rgb(total_luminance, luminance_contribution)
            lights.append(
                LightComputation(
                    name=light.name,
                    s=light_data["s"],
                    R2=light_data["R2"],
                    cos_alpha=light_data["cos_alpha"],
                    cos_alpha_clamped=light_data["cos_alpha_clamped"],
                    cos_theta=light_data["cos_theta"],
                    cos_theta_clamped=light_data["cos_theta_clamped"],
                    I=light_data["I"],
                    E=light_data["E"],
                    h=brdf_data["h"],
                    h_dot_n=brdf_data["h_dot_n"],
                    h_dot_n_clamped=brdf_data["h_dot_n_clamped"],
                    brdf=brdf_data["brdf"],
                    luminance_contribution=luminance_contribution,
                    distance_too_small=light_data["distance_too_small"],
                    half_vector_degenerate=brdf_data["half_vector_degenerate"],
                )
            )

        points.append(
            PointComputation(
                point_id=point_id,
                local_point=local_point,
                global_point=global_point,
                lights=tuple(lights),
                L=total_luminance,
            )
        )

    return SceneResult(normal=normal, points=tuple(points))
