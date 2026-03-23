from __future__ import annotations

import argparse
from dataclasses import replace
from pathlib import Path

from labs.lab2.report_utils import render_console_table, save_report_csv, save_report_json
from labs.lab2.solver import (
    SUPPORTED_METHODS,
    default_config_path,
    load_config,
    resolve_enabled_methods,
    solve_lab2,
)


def build_parser() -> argparse.ArgumentParser:
    """Build parser for lab2 CLI."""

    parser = argparse.ArgumentParser(
        description="Lab 2: Monte Carlo integration of x^2 on a finite interval.",
    )
    parser.add_argument(
        "--input",
        default=str(default_config_path()),
        help="Path to lab2 configuration JSON.",
    )
    parser.add_argument(
        "--output",
        help="Path to output JSON report.",
    )
    parser.add_argument(
        "--csv",
        help="Path to output CSV table.",
    )
    parser.add_argument(
        "--seed",
        type=int,
        help="Fixed random seed for reproducible pseudo-random sampling.",
    )
    parser.add_argument(
        "--table",
        action="store_true",
        help="Print the result table to console explicitly.",
    )
    parser.add_argument(
        "--repeats",
        type=int,
        default=1,
        help="Repeat the whole experiment several times and average the results.",
    )
    parser.add_argument(
        "--only-method",
        action="append",
        choices=SUPPORTED_METHODS,
        default=[],
        help="Run only the selected method. Can be passed multiple times.",
    )
    parser.add_argument(
        "--skip-method",
        action="append",
        choices=SUPPORTED_METHODS,
        default=[],
        help="Disable one method from the current run. Can be passed multiple times.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run lab2 from command line arguments."""

    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        config_path = Path(args.input)
        config = load_config(config_path)
        enabled_methods = resolve_enabled_methods(
            config.enabled_methods,
            include_methods=tuple(args.only_method),
            exclude_methods=tuple(args.skip_method),
        )
        config = replace(config, enabled_methods=enabled_methods)
        report = solve_lab2(config, seed=args.seed, repeats=args.repeats)

        if args.output:
            save_report_json(Path(args.output), report)
        if args.csv:
            save_report_csv(Path(args.csv), report)

        print("Лабораторная работа 2. Расчёт интеграла методом Монте-Карло")
        print(f"Конфигурационный файл: {config_path}")
        print(f"Истинное значение интеграла: {report.true_integral}")
        print("Активные методы: " + ", ".join(report.config.enabled_methods))
        if report.repeats > 1:
            print(f"Число независимых прогонов: {report.repeats}")
        if args.seed is not None:
            print(f"Фиксированный seed: {args.seed}")
        if args.output:
            print(f"JSON-отчёт: {args.output}")
        if args.csv:
            print(f"CSV-таблица: {args.csv}")
        if args.table or not args.output or not args.csv:
            print()
            print(render_console_table(report))
    except Exception as exc:  # noqa: BLE001 - CLI must show readable errors.
        print(f"Error: {exc}")
        return 1
    return 0
