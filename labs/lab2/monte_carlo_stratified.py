from __future__ import annotations

import random

from labs.lab2.analytic import integrand
from labs.lab2.models import StratumContribution, StratifiedEstimate


def build_strata(interval_start: float, interval_end: float, step: float) -> tuple[tuple[float, float], ...]:
    """Split [a, b] into consecutive strata with the given step."""

    if interval_end <= interval_start:
        raise ValueError("Integration interval must satisfy a < b.")
    if step <= 0.0:
        raise ValueError("Stratification step must be positive.")

    strata: list[tuple[float, float]] = []
    current = interval_start
    while current < interval_end:
        next_point = min(interval_end, current + step)
        strata.append((current, next_point))
        current = next_point
    return tuple(strata)


def _allocate_samples(sample_count: int, strata_count: int) -> tuple[int, ...]:
    if sample_count <= 0:
        raise ValueError("sample_count must be positive.")
    base = sample_count // strata_count
    remainder = sample_count % strata_count
    return tuple(base + (1 if index < remainder else 0) for index in range(strata_count))


def estimate_stratified_monte_carlo(
    interval_start: float,
    interval_end: float,
    sample_count: int,
    step: float,
    rng: random.Random,
) -> StratifiedEstimate:
    """Estimate the integral by averaging inside each stratum separately."""

    strata = build_strata(interval_start, interval_end, step)
    allocations = _allocate_samples(sample_count, len(strata))
    contributions: list[StratumContribution] = []
    total_estimate = 0.0

    if len(strata) != len(allocations):
        raise ValueError("Strata and allocation lengths must match.")

    for (start, end), stratum_sample_count in zip(strata, allocations):
        width = end - start
        if stratum_sample_count == 0:
            contribution = StratumContribution(
                start=start,
                end=end,
                sample_count=0,
                mean_value=0.0,
                contribution=0.0,
            )
        else:
            sample_sum = 0.0
            for _ in range(stratum_sample_count):
                x = rng.uniform(start, end)
                sample_sum += integrand(x)
            mean_value = sample_sum / stratum_sample_count
            weighted_contribution = width * mean_value
            contribution = StratumContribution(
                start=start,
                end=end,
                sample_count=stratum_sample_count,
                mean_value=mean_value,
                contribution=weighted_contribution,
            )
            total_estimate += weighted_contribution
        contributions.append(contribution)

    return StratifiedEstimate(estimate=total_estimate, strata=tuple(contributions))
