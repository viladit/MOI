from __future__ import annotations

import csv
import json
import math
from pathlib import Path
from typing import Any

from labs.lab1.geometry import normalize
from labs.lab1.lighting import vector_or_none_to_json
from labs.lab1.models import (
    PointComputation,
    PointLight,
    RGB,
    SceneInput,
    SceneResult,
    SurfaceProperties,
    Triangle,
    Vector2,
    Vector3,
    ViewDirection,
)


def _ensure_mapping(value: Any, *, field_name: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError(f"{field_name} must be a JSON object.")
    return value


def _ensure_sequence(value: Any, *, field_name: str, length: int) -> list[Any]:
    if not isinstance(value, list) or len(value) != length:
        raise ValueError(f"{field_name} must be a JSON array of length {length}.")
    return value


def _parse_float(value: Any, *, field_name: str) -> float:
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        raise ValueError(f"{field_name} must be a real number.")
    value = float(value)
    if not math.isfinite(value):
        raise ValueError(f"{field_name} must be finite.")
    return value


def _parse_vector3(value: Any, *, field_name: str) -> Vector3:
    items = _ensure_sequence(value, field_name=field_name, length=3)
    return (
        _parse_float(items[0], field_name=f"{field_name}[0]"),
        _parse_float(items[1], field_name=f"{field_name}[1]"),
        _parse_float(items[2], field_name=f"{field_name}[2]"),
    )


def _parse_vector2(value: Any, *, field_name: str) -> Vector2:
    items = _ensure_sequence(value, field_name=field_name, length=2)
    return (
        _parse_float(items[0], field_name=f"{field_name}[0]"),
        _parse_float(items[1], field_name=f"{field_name}[1]"),
    )


def _parse_rgb(value: Any, *, field_name: str) -> RGB:
    rgb = _parse_vector3(value, field_name=field_name)
    if any(component < 0.0 for component in rgb):
        raise ValueError(f"{field_name} must contain non-negative RGB components.")
    return rgb


def _parse_scene_input(raw_data: Any) -> SceneInput:
    """Validate a Python object and convert it to SceneInput."""

    if not isinstance(raw_data, dict):
        raise ValueError("Top-level JSON value must be an object.")

    triangle_raw = _ensure_mapping(raw_data.get("triangle"), field_name="triangle")
    lights_raw = raw_data.get("lights")
    surface_raw = _ensure_mapping(raw_data.get("surface"), field_name="surface")
    view_raw = _ensure_mapping(raw_data.get("view"), field_name="view")
    points_raw = raw_data.get("points_local")

    if not isinstance(lights_raw, list) or not lights_raw:
        raise ValueError("lights must be a non-empty JSON array.")
    if not isinstance(points_raw, list) or not points_raw:
        raise ValueError("points_local must be a non-empty JSON array.")

    triangle = Triangle(
        P0=_parse_vector3(triangle_raw.get("P0"), field_name="triangle.P0"),
        P1=_parse_vector3(triangle_raw.get("P1"), field_name="triangle.P1"),
        P2=_parse_vector3(triangle_raw.get("P2"), field_name="triangle.P2"),
    )

    lights: list[PointLight] = []
    for index, light_raw in enumerate(lights_raw):
        light_data = _ensure_mapping(light_raw, field_name=f"lights[{index}]")
        name = light_data.get("name")
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"lights[{index}].name must be a non-empty string.")
        direction = normalize(
            _parse_vector3(light_data.get("O"), field_name=f"lights[{index}].O"),
            vector_name=f"lights[{index}].O",
        )
        lights.append(
            PointLight(
                name=name,
                I0=_parse_rgb(light_data.get("I0"), field_name=f"lights[{index}].I0"),
                O=direction,
                PL=_parse_vector3(light_data.get("PL"), field_name=f"lights[{index}].PL"),
            )
        )

    surface = SurfaceProperties(
        K=_parse_rgb(surface_raw.get("K"), field_name="surface.K"),
        kd=_parse_float(surface_raw.get("kd"), field_name="surface.kd"),
        ks=_parse_float(surface_raw.get("ks"), field_name="surface.ks"),
        ke=_parse_float(surface_raw.get("ke"), field_name="surface.ke"),
    )

    view = ViewDirection(
        V=normalize(
            _parse_vector3(view_raw.get("V"), field_name="view.V"),
            vector_name="view.V",
        )
    )

    points_local = tuple(
        _parse_vector2(point_raw, field_name=f"points_local[{index}]")
        for index, point_raw in enumerate(points_raw)
    )

    return SceneInput(
        triangle=triangle,
        lights=tuple(lights),
        surface=surface,
        view=view,
        points_local=points_local,
    )


def load_input_data(path: Path) -> SceneInput:
    """Load and validate input JSON from a file."""

    try:
        raw_data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ValueError(f"Input file does not exist: {path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON format in {path}: {exc}") from exc

    return _parse_scene_input(raw_data)


def load_input_data_from_json_text(text: str) -> SceneInput:
    """Load and validate input JSON from a raw string."""

    try:
        raw_data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON format: {exc}") from exc
    return _parse_scene_input(raw_data)


def _point_to_dict(point: PointComputation) -> dict[str, Any]:
    return {
        "point_id": point.point_id,
        "local_point": list(point.local_point),
        "global_point": list(point.global_point),
        "lights": [
            {
                "name": light.name,
                "s": list(light.s),
                "R2": light.R2,
                "cos_alpha": light.cos_alpha,
                "cos_alpha_clamped": light.cos_alpha_clamped,
                "cos_theta": light.cos_theta,
                "cos_theta_clamped": light.cos_theta_clamped,
                "I": list(light.I),
                "E": list(light.E),
                "h": vector_or_none_to_json(light.h),
                "h_dot_n": light.h_dot_n,
                "h_dot_n_clamped": light.h_dot_n_clamped,
                "brdf": list(light.brdf),
                "luminance_contribution": list(light.luminance_contribution),
                "distance_too_small": light.distance_too_small,
                "half_vector_degenerate": light.half_vector_degenerate,
            }
            for light in point.lights
        ],
        "L": list(point.L),
    }


def scene_result_to_dict(result: SceneResult) -> dict[str, Any]:
    """Convert computation result to a JSON-friendly dictionary."""

    return {
        "normal": list(result.normal),
        "points": [_point_to_dict(point) for point in result.points],
    }


def save_json_output(path: Path, result: SceneResult) -> None:
    """Save computation result as formatted JSON."""

    payload = scene_result_to_dict(result)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


def save_report_csv(path: Path, result: SceneResult) -> None:
    """Save a compact CSV report for reporting purposes."""

    path.parent.mkdir(parents=True, exist_ok=True)
    light_names = [light.name for light in result.points[0].lights] if result.points else []
    fieldnames = ["point_id", "x_local", "y_local", "Px", "Py", "Pz", "Lr", "Lg", "Lb"]
    for name in light_names:
        fieldnames.extend([f"E_{name}_r", f"E_{name}_g", f"E_{name}_b"])

    with path.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        for point in result.points:
            row = {
                "point_id": point.point_id,
                "x_local": point.local_point[0],
                "y_local": point.local_point[1],
                "Px": point.global_point[0],
                "Py": point.global_point[1],
                "Pz": point.global_point[2],
                "Lr": point.L[0],
                "Lg": point.L[1],
                "Lb": point.L[2],
            }
            for light in point.lights:
                row[f"E_{light.name}_r"] = light.E[0]
                row[f"E_{light.name}_g"] = light.E[1]
                row[f"E_{light.name}_b"] = light.E[2]
            writer.writerow(row)
