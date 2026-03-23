from __future__ import annotations

from labs.lab2.analytic import analytic_integral


def test_analytic_integral_exact_value() -> None:
    assert analytic_integral(2.0, 5.0) == 39.0

