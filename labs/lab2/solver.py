from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path
from typing import Any

from common.math_utils import absolute_error, monte_carlo_error_estimate
from common.random_utils import derive_seed, make_child_rng
from labs.lab2.analytic import analytic_integral
from labs.lab2.models import IntegrationConfig, IntegrationResultRow, Lab2Report
from labs.lab2.monte_carlo_basic import estimate_basic_monte_carlo
from labs.lab2.monte_carlo_importance import PolynomialPDF
from labs.lab2.monte_carlo_importance import estimate_importance_sampling
from labs.lab2.monte_carlo_multiple_importance import (
    estimate_multiple_importance_sampling,
    mis_variant_label,
)
from labs.lab2.monte_carlo_russian_roulette import estimate_russian_roulette
from labs.lab2.monte_carlo_stratified import estimate_stratified_monte_carlo

SUPPORTED_METHODS = (
    "analytic",
    "basic_monte_carlo",
    "stratified_monte_carlo",
    "importance_sampling",
    "multiple_importance_sampling",
    "russian_roulette",
)


def default_config_path() -> Path:
    """Return the bundled example configuration path."""

    return Path(__file__).resolve().parent / "examples" / "sample_config.json"


def _parse_float(value: Any, *, field_name: str) -> float:
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        raise ValueError(f"{field_name} must be a real number.")
    return float(value)


def _parse_positive_int_list(value: Any, *, field_name: str) -> tuple[int, ...]:
    if not isinstance(value, list) or not value:
        raise ValueError(f"{field_name} must be a non-empty list.")
    parsed: list[int] = []
    for index, item in enumerate(value):
        if not isinstance(item, int) or isinstance(item, bool) or item <= 0:
            raise ValueError(f"{field_name}[{index}] must be a positive integer.")
        parsed.append(item)
    return tuple(parsed)


def _parse_positive_float_list(value: Any, *, field_name: str) -> tuple[float, ...]:
    if not isinstance(value, list) or not value:
        raise ValueError(f"{field_name} must be a non-empty list.")
    parsed: list[float] = []
    for index, item in enumerate(value):
        parsed_value = _parse_float(item, field_name=f"{field_name}[{index}]")
        if parsed_value <= 0.0:
            raise ValueError(f"{field_name}[{index}] must be positive.")
        parsed.append(parsed_value)
    return tuple(parsed)


def _parse_enabled_methods(value: Any) -> tuple[str, ...]:
    """Parse optional enabled method list from config."""

    if value is None:
        return SUPPORTED_METHODS
    if not isinstance(value, list) or not value:
        raise ValueError("enabled_methods must be a non-empty list when provided.")

    parsed: list[str] = []
    for index, item in enumerate(value):
        if not isinstance(item, str):
            raise ValueError(f"enabled_methods[{index}] must be a string.")
        method = item.strip()
        if method not in SUPPORTED_METHODS:
            raise ValueError(
                "enabled_methods contains unsupported method "
                f"{method!r}. Supported methods: {', '.join(SUPPORTED_METHODS)}."
            )
        if method not in parsed:
            parsed.append(method)
    return tuple(parsed)


def resolve_enabled_methods(
    config_methods: tuple[str, ...],
    *,
    include_methods: tuple[str, ...] = (),
    exclude_methods: tuple[str, ...] = (),
) -> tuple[str, ...]:
    """Resolve the final active method list from config and CLI overrides."""

    enabled = list(config_methods)
    if include_methods:
        enabled = [method for method in enabled if method in include_methods]
    if exclude_methods:
        enabled = [method for method in enabled if method not in exclude_methods]
    if not enabled:
        raise ValueError("No methods left to run after applying enabled/disabled filters.")
    return tuple(enabled)


def load_config(path: Path) -> IntegrationConfig:
    """Load lab2 configuration from JSON."""

    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ValueError(f"Config file not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {path}: {exc}") from exc

    if not isinstance(raw, dict):
        raise ValueError("Top-level config value must be an object.")

    interval = raw.get("interval")
    if not isinstance(interval, list) or len(interval) != 2:
        raise ValueError("interval must be a JSON array [a, b].")
    interval_start = _parse_float(interval[0], field_name="interval[0]")
    interval_end = _parse_float(interval[1], field_name="interval[1]")
    if interval_end <= interval_start:
        raise ValueError("interval must satisfy a < b.")

    mis_raw = raw.get("mis")
    if not isinstance(mis_raw, dict):
        raise ValueError("mis must be an object.")
    mis_powers_raw = mis_raw.get("powers")
    if not isinstance(mis_powers_raw, list) or len(mis_powers_raw) != 2:
        raise ValueError("mis.powers must contain exactly two powers.")
    mis_powers = tuple(
        int(_parse_float(item, field_name=f"mis.powers[{index}]"))
        for index, item in enumerate(mis_powers_raw)
    )
    if any(power < 1 for power in mis_powers):
        raise ValueError("mis.powers must be >= 1.")
    heuristics_raw = mis_raw.get("heuristics")
    if not isinstance(heuristics_raw, list) or not heuristics_raw:
        raise ValueError("mis.heuristics must be a non-empty list.")
    heuristics = tuple(str(item) for item in heuristics_raw)

    return IntegrationConfig(
        interval_start=interval_start,
        interval_end=interval_end,
        enabled_methods=_parse_enabled_methods(raw.get("enabled_methods")),
        sample_sizes=_parse_positive_int_list(raw.get("sample_sizes"), field_name="sample_sizes"),
        stratified_steps=_parse_positive_float_list(
            raw.get("stratified_steps"),
            field_name="stratified_steps",
        ),
        importance_powers=tuple(
            int(value)
            for value in _parse_positive_int_list(
                raw.get("importance_powers"),
                field_name="importance_powers",
            )
        ),
        mis_powers=(mis_powers[0], mis_powers[1]),
        mis_heuristics=heuristics,
        russian_roulette_survival_probabilities=_parse_positive_float_list(
            raw.get("russian_roulette_survival_probabilities"),
            field_name="russian_roulette_survival_probabilities",
        ),
    )


def _build_row(
    *,
    method: str,
    variant: str,
    sample_count: int,
    estimated_integral: float,
    true_integral: float,
) -> IntegrationResultRow:
    return IntegrationResultRow(
        method=method,
        variant=variant,
        N=sample_count,
        estimated_integral=estimated_integral,
        true_integral=true_integral,
        abs_error=absolute_error(estimated_integral, true_integral),
        estimated_error=monte_carlo_error_estimate(true_integral, sample_count),
    )


def _solve_lab2_single_run(config: IntegrationConfig, seed: int | None = None) -> Lab2Report:
    """Run one Monte Carlo experiment batch for laboratory work 2."""

    true_integral = analytic_integral(config.interval_start, config.interval_end)
    enabled_methods = set(config.enabled_methods)
    results: list[IntegrationResultRow] = []
    if "analytic" in enabled_methods:
        results.append(
            IntegrationResultRow(
                method="analytic",
                variant="exact",
                N=0,
                estimated_integral=true_integral,
                true_integral=true_integral,
                abs_error=0.0,
                estimated_error=0.0,
            )
        )

    pdfs = {
        power: PolynomialPDF(
            power=power,
            interval_start=config.interval_start,
            interval_end=config.interval_end,
        )
        for power in config.importance_powers
    }
    mis_pdf1 = PolynomialPDF(
        power=config.mis_powers[0],
        interval_start=config.interval_start,
        interval_end=config.interval_end,
    )
    mis_pdf2 = PolynomialPDF(
        power=config.mis_powers[1],
        interval_start=config.interval_start,
        interval_end=config.interval_end,
    )

    for sample_count in config.sample_sizes:
        if "basic_monte_carlo" in enabled_methods:
            basic_rng = make_child_rng(seed, "basic", sample_count)
            basic_estimate = estimate_basic_monte_carlo(
                config.interval_start,
                config.interval_end,
                sample_count,
                basic_rng,
            )
            results.append(
                _build_row(
                    method="basic_monte_carlo",
                    variant="uniform",
                    sample_count=sample_count,
                    estimated_integral=basic_estimate,
                    true_integral=true_integral,
                )
            )

        if "stratified_monte_carlo" in enabled_methods:
            for step in config.stratified_steps:
                stratified_rng = make_child_rng(seed, "stratified", step, sample_count)
                stratified_estimate = estimate_stratified_monte_carlo(
                    config.interval_start,
                    config.interval_end,
                    sample_count,
                    step,
                    stratified_rng,
                )
                results.append(
                    _build_row(
                        method="stratified_monte_carlo",
                        variant=f"step={step}",
                        sample_count=sample_count,
                        estimated_integral=stratified_estimate.estimate,
                        true_integral=true_integral,
                    )
                )

        if "importance_sampling" in enabled_methods:
            for power, pdf in pdfs.items():
                importance_rng = make_child_rng(seed, "importance", power, sample_count)
                importance_estimate = estimate_importance_sampling(sample_count, pdf, importance_rng)
                results.append(
                    _build_row(
                        method="importance_sampling",
                        variant=pdf.variant_label,
                        sample_count=sample_count,
                        estimated_integral=importance_estimate,
                        true_integral=true_integral,
                    )
                )

        if "multiple_importance_sampling" in enabled_methods:
            for heuristic in config.mis_heuristics:
                mis_rng = make_child_rng(seed, "mis", heuristic, sample_count)
                mis_estimate = estimate_multiple_importance_sampling(
                    sample_count,
                    mis_pdf1,
                    mis_pdf2,
                    heuristic=heuristic,
                    rng=mis_rng,
                )
                results.append(
                    _build_row(
                        method="multiple_importance_sampling",
                        variant=mis_variant_label(mis_pdf1, mis_pdf2, heuristic),
                        sample_count=sample_count,
                        estimated_integral=mis_estimate,
                        true_integral=true_integral,
                    )
                )

        if "russian_roulette" in enabled_methods:
            for survival_probability in config.russian_roulette_survival_probabilities:
                roulette_rng = make_child_rng(seed, "roulette", survival_probability, sample_count)
                roulette_estimate = estimate_russian_roulette(
                    config.interval_start,
                    config.interval_end,
                    sample_count,
                    survival_probability,
                    roulette_rng,
                )
                results.append(
                    _build_row(
                        method="russian_roulette",
                        variant=f"survival_probability={survival_probability}",
                        sample_count=sample_count,
                        estimated_integral=roulette_estimate,
                        true_integral=true_integral,
                    )
                )

    return Lab2Report(config=config, true_integral=true_integral, results=tuple(results), repeats=1)


def solve_lab2(
    config: IntegrationConfig,
    seed: int | None = None,
    *,
    repeats: int = 1,
) -> Lab2Report:
    """Run one or multiple experiment batches for laboratory work 2."""

    if repeats <= 0:
        raise ValueError("repeats must be positive.")
    if repeats == 1:
        return _solve_lab2_single_run(config, seed)

    reports = [
        _solve_lab2_single_run(config, derive_seed(seed, "repeat", repeat_index))
        for repeat_index in range(repeats)
    ]

    grouped: dict[tuple[str, str, int], list[IntegrationResultRow]] = defaultdict(list)
    row_order: list[tuple[str, str, int]] = []
    for row in reports[0].results:
        key = (row.method, row.variant, row.N)
        row_order.append(key)

    for report in reports:
        for row in report.results:
            grouped[(row.method, row.variant, row.N)].append(row)

    aggregated_rows: list[IntegrationResultRow] = []
    for key in row_order:
        rows = grouped[key]
        mean_estimated_integral = sum(row.estimated_integral for row in rows) / repeats
        mean_abs_error = sum(row.abs_error for row in rows) / repeats
        estimated_error = rows[0].estimated_error
        true_integral = rows[0].true_integral
        aggregated_rows.append(
            IntegrationResultRow(
                method=rows[0].method,
                variant=rows[0].variant,
                N=rows[0].N,
                estimated_integral=mean_estimated_integral,
                true_integral=true_integral,
                abs_error=mean_abs_error,
                estimated_error=estimated_error,
            )
        )

    return Lab2Report(
        config=config,
        true_integral=reports[0].true_integral,
        results=tuple(aggregated_rows),
        repeats=repeats,
    )
