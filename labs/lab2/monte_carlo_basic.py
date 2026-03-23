from __future__ import annotations

import random

from labs.lab2.analytic import integrand


def estimate_basic_monte_carlo(
    interval_start: float,
    interval_end: float,
    sample_count: int,
    rng: random.Random,
) -> float:
    """Estimate the integral using plain uniform Monte Carlo."""

    if sample_count <= 0:
        raise ValueError("sample_count must be positive.")
    if interval_end <= interval_start:
        raise ValueError("Integration interval must satisfy a < b.")

    total = 0.0
    for _ in range(sample_count):
        x = rng.uniform(interval_start, interval_end)
        total += integrand(x)
    return (interval_end - interval_start) * total / sample_count

