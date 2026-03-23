from __future__ import annotations

import argparse
import sys
from pathlib import Path

from labs.lab1.io_utils import load_input_data, save_json_output, save_report_csv
from labs.lab1.solver import solve_scene


def format_float(value: float) -> str:
    """Format floats compactly for CLI output."""

    return f"{value:.6f}".rstrip("0").rstrip(".")


def format_vector(values: tuple[float, ...]) -> str:
    """Format vectors with compact numeric output."""

    return "(" + ", ".join(format_float(value) for value in values) + ")"


def print_lab1_summary(scene_result, input_path: Path, output_path: Path) -> None:
    """Print a readable Russian summary for Lab 1 CLI mode."""

    print("Расчёт освещённости и яркости завершён.")
    print(f"Входной файл: {input_path}")
    print(f"Выходной файл: {output_path}")
    print(f"Нормаль треугольника: {format_vector(scene_result.normal)}")
    print(f"Количество обработанных точек: {len(scene_result.points)}")
    print()

    for point in scene_result.points:
        print(f"Точка #{point.point_id}")
        print(f"  Локальные координаты: {format_vector(point.local_point)}")
        print(f"  Глобальные координаты: {format_vector(point.global_point)}")
        print(f"  Нормаль поверхности: {format_vector(scene_result.normal)}")
        print(f"  Итоговая яркость L(RGB): {format_vector(point.L)}")
        print("  Источники света:")

        for light in point.lights:
            print(f"    Источник {light.name}")
            print(f"      Вектор s: {format_vector(light.s)}")
            print(f"      Квадрат расстояния R^2: {format_float(light.R2)}")
            print(
                "      cos(alpha) / после отсечения: "
                f"{format_float(light.cos_alpha)} / "
                f"{format_float(light.cos_alpha_clamped)}"
            )
            print(
                "      cos(theta) / после отсечения: "
                f"{format_float(light.cos_theta)} / "
                f"{format_float(light.cos_theta_clamped)}"
            )
            print(f"      Сила излучения I(RGB, s): {format_vector(light.I)}")
            print(f"      Освещённость E(RGB): {format_vector(light.E)}")
            if light.h is not None:
                print(f"      Средний вектор h: {format_vector(light.h)}")
            else:
                print("      Средний вектор h: не определён")
            print(
                "      h·N / после отсечения: "
                f"{format_float(light.h_dot_n)} / "
                f"{format_float(light.h_dot_n_clamped)}"
            )
            print(f"      BRDF(RGB): {format_vector(light.brdf)}")
            print(
                "      Вклад источника в яркость: "
                f"{format_vector(light.luminance_contribution)}"
            )
            if light.distance_too_small:
                print("      Примечание: расстояние до источника слишком мало")
            if light.half_vector_degenerate:
                print("      Примечание: средний вектор вырожден")
        print()


def build_lab1_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Lab 1: compute illuminance and radiance for points on a triangle plane."
    )
    parser.add_argument(
        "--gui",
        action="store_true",
        help="Launch interactive desktop GUI with live recomputation.",
    )
    parser.add_argument(
        "--web",
        action="store_true",
        help="Launch interactive local web UI with live recomputation.",
    )
    parser.add_argument(
        "--input",
        help="Path to input JSON file.",
    )
    parser.add_argument(
        "--output",
        help="Path to output JSON file.",
    )
    parser.add_argument(
        "--report-table",
        action="store_true",
        help="Additionally save a CSV report table next to the JSON output.",
    )
    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="Host for --web mode. Default: 127.0.0.1.",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port for --web mode. Default: 8000.",
    )
    return parser


def run_lab1(argv: list[str] | None = None) -> int:
    parser = build_lab1_parser()
    args = parser.parse_args(argv)

    if args.gui and args.web:
        parser.error("Use only one interactive mode: --gui or --web.")

    if args.gui:
        try:
            from labs.lab1.gui import launch_gui

            launch_gui(Path(args.input) if args.input else None)
        except ModuleNotFoundError as exc:
            if exc.name == "_tkinter":
                print(
                    "Error: tkinter is not available in this Python build. "
                    "Install Python with Tk support to use --gui, or run --web instead.",
                    file=sys.stderr,
                )
                return 1
            print(f"Error: {exc}", file=sys.stderr)
            return 1
        except Exception as exc:  # noqa: BLE001 - user-facing launcher.
            print(f"Error: {exc}", file=sys.stderr)
            return 1
        return 0

    if args.web:
        try:
            from labs.lab1.web_ui import launch_web_ui

            launch_web_ui(
                initial_input_path=Path(args.input) if args.input else None,
                host=args.host,
                port=args.port,
            )
        except Exception as exc:  # noqa: BLE001 - user-facing launcher.
            print(f"Error: {exc}", file=sys.stderr)
            return 1
        return 0

    if not args.input or not args.output:
        parser.error("--input and --output are required unless --gui or --web is used.")

    input_path = Path(args.input)
    output_path = Path(args.output)

    try:
        scene_input = load_input_data(input_path)
        scene_result = solve_scene(scene_input)
        save_json_output(output_path, scene_result)

        print_lab1_summary(scene_result, input_path, output_path)

        if args.report_table:
            csv_path = output_path.with_name(f"{output_path.stem}_report.csv")
            save_report_csv(csv_path, scene_result)
            print(f"CSV-таблица сохранена: {csv_path}")

    except Exception as exc:  # noqa: BLE001 - CLI should present readable errors.
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    return 0


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "lab2":
        from labs.lab2.cli import main as lab2_main

        return lab2_main(argv[1:])
    if argv and argv[0] == "lab1":
        return run_lab1(argv[1:])
    return run_lab1(argv)


if __name__ == "__main__":
    raise SystemExit(main())
