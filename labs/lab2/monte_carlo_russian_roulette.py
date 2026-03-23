from __future__ import annotations

import random

from labs.lab2.analytic import integrand


def estimate_russian_roulette(
    interval_start: float,
    interval_end: float,
    sample_count: int,
    survival_probability: float,
    rng: random.Random,
) -> float:
    """Estimate the integral using Russian roulette with survival correction.

    For each uniform sample x we compute the basic Monte Carlo contribution
    c = (b - a) * f(x). The contribution survives with probability q.
    If it survives, we divide it by q. Then E[survive * c / q] = c, so the
    estimator stays unbiased.
    """

    if sample_count <= 0:
        raise ValueError("sample_count must be positive.")
    if not 0.0 < survival_probability <= 1.0:
        raise ValueError("survival_probability must belong to (0, 1].")

    total = 0.0
    width = interval_end - interval_start
    for _ in range(sample_count):
        x = rng.uniform(interval_start, interval_end)
        contribution = width * integrand(x)
        if rng.random() <= survival_probability:
            total += contribution / survival_probability
    return total / sample_count

