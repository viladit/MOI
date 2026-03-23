from __future__ import annotations

import math


def absolute_error(estimated: float, true_value: float) -> float:
    """Return absolute integration error."""

    return abs(estimated - true_value)


def monte_carlo_error_estimate(true_integral: float, sample_count: int) -> float:
    """Return the required reference estimate ΔI = I_true / sqrt(N)."""

    if sample_count <= 0:
        return 0.0
    return true_integral / math.sqrt(sample_count)

