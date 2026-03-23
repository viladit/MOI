from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

import pytest

from labs.lab1.io_utils import load_input_data_from_json_text, scene_result_to_dict
from labs.lab1.models import PointLight, SceneInput, SurfaceProperties, Triangle, ViewDirection
from labs.lab1.solver import solve_scene


def test_total_luminance_analytic_case() -> None:
    scene_input = SceneInput(
        triangle=Triangle(
            P0=(0.0, 0.0, 0.0),
            P1=(1.0, 0.0, 0.0),
            P2=(0.0, 1.0, 0.0),
        ),
        lights=(
            PointLight(
                name="L1",
                I0=(100.0, 50.0, 25.0),
                O=(0.0, 0.0, -1.0),
                PL=(0.0, 0.0, 1.0),
            ),
        ),
        surface=SurfaceProperties(K=(1.0, 1.0, 1.0), kd=1.0, ks=0.0, ke=10.0),
        view=ViewDirection(V=(0.0, 0.0, 1.0)),
        points_local=((0.0, 0.0),),
    )

    result = solve_scene(scene_input)

    expected = tuple(component / math.pi for component in (100.0, 50.0, 25.0))
    assert result.normal == pytest.approx((0.0, 0.0, -1.0))
    assert result.points[0].L == pytest.approx(expected)


def test_total_luminance_is_zero_for_observer_behind_surface() -> None:
    scene_input = SceneInput(
        triangle=Triangle(
            P0=(0.0, 0.0, 0.0),
            P1=(1.0, 0.0, 0.0),
            P2=(0.0, 1.0, 0.0),
        ),
        lights=(
            PointLight(
                name="L1",
                I0=(100.0, 50.0, 25.0),
                O=(0.0, 0.0, -1.0),
                PL=(0.0, 0.0, 1.0),
            ),
        ),
        surface=SurfaceProperties(K=(1.0, 1.0, 1.0), kd=1.0, ks=0.5, ke=10.0),
        view=ViewDirection(V=(0.0, 0.0, -1.0)),
        points_local=((0.0, 0.0),),
    )

    result = solve_scene(scene_input)

    assert result.normal == pytest.approx((0.0, 0.0, -1.0))
    assert result.points[0].L == pytest.approx((0.0, 0.0, 0.0))
    assert result.points[0].lights[0].brdf == pytest.approx((0.0, 0.0, 0.0))


def test_cli_smoke(tmp_path: Path) -> None:
    project_root = Path(__file__).resolve().parents[3]
    input_path = project_root / "labs" / "lab1" / "examples" / "sample_input.json"
    output_path = tmp_path / "output.json"

    completed = subprocess.run(
        [sys.executable, "app.py", "--input", str(input_path), "--output", str(output_path)],
        cwd=project_root,
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0, completed.stderr
    assert output_path.exists()

    payload = json.loads(output_path.read_text(encoding="utf-8"))
    assert "normal" in payload
    assert "points" in payload
    assert payload["points"]
    assert "L" in payload["points"][0]


def test_json_text_loader_and_result_serialization() -> None:
    scene_input = load_input_data_from_json_text(
        json.dumps(
            {
                "triangle": {
                    "P0": [0.0, 0.0, 0.0],
                    "P1": [1.0, 0.0, 0.0],
                    "P2": [0.0, 1.0, 0.0],
                },
                "lights": [
                    {
                        "name": "L1",
                        "I0": [10.0, 20.0, 30.0],
                        "O": [0.0, 0.0, -1.0],
                        "PL": [0.0, 0.0, 1.0],
                    }
                ],
                "surface": {
                    "K": [1.0, 1.0, 1.0],
                    "kd": 1.0,
                    "ks": 0.0,
                    "ke": 1.0,
                },
                "view": {"V": [0.0, 0.0, 1.0]},
                "points_local": [[0.0, 0.0]],
            }
        )
    )

    result = solve_scene(scene_input)
    payload = scene_result_to_dict(result)

    assert payload["normal"] == pytest.approx([0.0, 0.0, -1.0])
    assert payload["points"][0]["lights"][0]["name"] == "L1"
    assert "L" in payload["points"][0]


def test_web_mode_requires_only_one_interactive_flag(tmp_path: Path) -> None:
    project_root = Path(__file__).resolve().parents[3]
    input_path = project_root / "labs" / "lab1" / "examples" / "sample_input.json"

    completed = subprocess.run(
        [
            sys.executable,
            "app.py",
            "--gui",
            "--web",
            "--input",
            str(input_path),
        ],
        cwd=project_root,
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode != 0
    assert "Use only one interactive mode" in completed.stderr
