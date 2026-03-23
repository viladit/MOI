from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


def test_lab2_cli_creates_json_and_csv(tmp_path: Path) -> None:
    project_root = Path(__file__).resolve().parents[3]
    input_path = project_root / "labs" / "lab2" / "examples" / "sample_config.json"
    output_path = tmp_path / "lab2_results.json"
    csv_path = tmp_path / "lab2_results.csv"

    completed = subprocess.run(
        [
            sys.executable,
            "app.py",
            "lab2",
            "--input",
            str(input_path),
            "--output",
            str(output_path),
            "--csv",
            str(csv_path),
            "--seed",
            "42",
        ],
        cwd=project_root,
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0, completed.stdout + completed.stderr
    assert output_path.exists()
    assert csv_path.exists()

    payload = json.loads(output_path.read_text(encoding="utf-8"))
    assert payload["true_integral"] == 39.0
    assert payload["results"]


def test_lab2_smoke_contains_all_variants(tmp_path: Path) -> None:
    project_root = Path(__file__).resolve().parents[3]
    input_path = project_root / "labs" / "lab2" / "examples" / "sample_config.json"
    output_path = tmp_path / "lab2_results.json"

    completed = subprocess.run(
        [
            sys.executable,
            "app.py",
            "lab2",
            "--input",
            str(input_path),
            "--output",
            str(output_path),
            "--seed",
            "42",
        ],
        cwd=project_root,
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0, completed.stdout + completed.stderr
    payload = json.loads(output_path.read_text(encoding="utf-8"))
    assert len(payload["results"]) == 45
