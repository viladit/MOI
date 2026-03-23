from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Any

from common.io_utils import write_csv_rows, write_json
from labs.lab2.models import IntegrationConfig, IntegrationResultRow, Lab2Report


def _format_float(value: float) -> str:
    """Format numeric values compactly for console output."""

    return f"{value:.6f}".rstrip("0").rstrip(".")


def _method_label(method: str) -> str:
    """Translate internal method identifiers into readable Russian labels."""

    labels = {
        "analytic": "Аналитический расчёт",
        "basic_monte_carlo": "Простой Монте-Карло",
        "stratified_monte_carlo": "Стратифицированный Монте-Карло",
        "importance_sampling": "Выборка по значимости",
        "multiple_importance_sampling": "Многократная выборка по значимости",
        "russian_roulette": "Русская рулетка",
    }
    return labels.get(method, method)


def _variant_label(row: IntegrationResultRow) -> str:
    """Translate internal variant labels into readable Russian text."""

    if row.method == "analytic":
        return "Точное значение"
    if row.method == "basic_monte_carlo":
        return "Равномерная выборка"
    if row.method == "stratified_monte_carlo":
        return row.variant.replace("step=", "Шаг разбиения = ")
    if row.method == "importance_sampling":
        return row.variant.replace("p(x)=", "Плотность p(x) = ")
    if row.method == "multiple_importance_sampling":
        return (
            row.variant.replace("MIS ", "")
            .replace("balance heuristic", "balance heuristic")
            .replace("power heuristic", "power heuristic")
        )
    if row.method == "russian_roulette":
        return row.variant.replace("survival_probability=", "Вероятность выживания q = ")
    return row.variant


def result_row_to_dict(row: IntegrationResultRow) -> dict[str, Any]:
    """Convert one result row to a JSON/CSV friendly dictionary."""

    return asdict(row)


def report_to_dict(report: Lab2Report) -> dict[str, Any]:
    """Convert the complete report to JSON-friendly structure."""

    return {
        "config": {
            "interval": [report.config.interval_start, report.config.interval_end],
            "enabled_methods": list(report.config.enabled_methods),
            "sample_sizes": list(report.config.sample_sizes),
            "stratified_steps": list(report.config.stratified_steps),
            "importance_powers": list(report.config.importance_powers),
            "mis": {
                "powers": list(report.config.mis_powers),
                "heuristics": list(report.config.mis_heuristics),
            },
            "russian_roulette_survival_probabilities": list(
                report.config.russian_roulette_survival_probabilities
            ),
        },
        "true_integral": report.true_integral,
        "repeats": report.repeats,
        "results": [result_row_to_dict(row) for row in report.results],
    }


def save_report_json(path: Path, report: Lab2Report) -> None:
    """Save full report as JSON."""

    write_json(path, report_to_dict(report))


def save_report_csv(path: Path, report: Lab2Report) -> None:
    """Save flat result table as CSV."""

    rows = [result_row_to_dict(row) for row in report.results]
    fieldnames = [
        "method",
        "variant",
        "N",
        "estimated_integral",
        "true_integral",
        "abs_error",
        "estimated_error",
    ]
    write_csv_rows(path, fieldnames, rows)


def render_console_table(report: Lab2Report) -> str:
    """Render a readable Russian console report grouped by sample size."""

    lines: list[str] = []
    lines.append("Результаты расчёта интеграла методом Монте-Карло")
    lines.append(
        "Интервал: "
        f"[{_format_float(report.config.interval_start)}, {_format_float(report.config.interval_end)}]"
    )
    lines.append(f"Истинное значение интеграла: {_format_float(report.true_integral)}")
    if report.repeats > 1:
        lines.append(
            f"Число независимых прогонов: {report.repeats}"
        )
        lines.append(
            "В таблице показаны средняя оценка интеграла и средняя абсолютная ошибка по всем прогонам."
        )
    lines.append("")

    analytic_row = next((row for row in report.results if row.method == "analytic"), None)
    if analytic_row is not None:
        lines.append("Аналитический результат")
        lines.append(
            "  "
            f"I = {_format_float(analytic_row.estimated_integral)}, "
            f"абсолютная ошибка = {_format_float(analytic_row.abs_error)}"
        )
        lines.append("")

    non_analytic_rows = [row for row in report.results if row.method != "analytic"]
    sample_sizes = sorted({row.N for row in non_analytic_rows})

    headers = [
        "Метод",
        "Вариант",
        "Оценка интеграла",
        "Абс. ошибка",
        "Оценка погрешности",
    ]

    for sample_size in sample_sizes:
        rows_for_n = [row for row in non_analytic_rows if row.N == sample_size]
        lines.append(f"N = {sample_size}")

        table_rows = [
            [
                _method_label(row.method),
                _variant_label(row),
                _format_float(row.estimated_integral),
                _format_float(row.abs_error),
                _format_float(row.estimated_error),
            ]
            for row in rows_for_n
        ]

        widths = [len(header) for header in headers]
        for row in table_rows:
            for index, cell in enumerate(row):
                widths[index] = max(widths[index], len(cell))

        header_line = " | ".join(
            header.ljust(widths[index]) for index, header in enumerate(headers)
        )
        separator = "-+-".join("-" * width for width in widths)
        lines.append(header_line)
        lines.append(separator)
        for row in table_rows:
            lines.append(
                " | ".join(
                    cell.ljust(widths[index]) for index, cell in enumerate(row)
                )
            )
        lines.append("")

    return "\n".join(lines).rstrip()
