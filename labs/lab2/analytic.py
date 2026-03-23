from __future__ import annotations


def integrand(x: float) -> float:
    """Target function f(x) = x^2."""

    return x * x


def analytic_integral(interval_start: float, interval_end: float) -> float:
    """Return the exact integral of x^2 on [a, b]."""

    if interval_end < interval_start:
        raise ValueError("Integration interval must satisfy a <= b.")
    return (interval_end**3 - interval_start**3) / 3.0

