from __future__ import annotations

import math

from common.random_utils import make_rng
from labs.lab2.monte_carlo_importance import PolynomialPDF
from labs.lab2.monte_carlo_multiple_importance import (
    compute_mis_weights,
    estimate_multiple_importance_sampling,
)


def test_mis_weights_sum_to_one_for_both_heuristics() -> None:
    pdf1 = PolynomialPDF(power=1, interval_start=2.0, interval_end=5.0)
    pdf2 = PolynomialPDF(power=3, interval_start=2.0, interval_end=5.0)

    for heuristic in ("balance", "power"):
        w1, w2 = compute_mis_weights(3.0, pdf1, pdf2, heuristic)
        assert math.isclose(w1 + w2, 1.0)


def test_mis_estimate_is_finite_for_both_heuristics() -> None:
    pdf1 = PolynomialPDF(power=1, interval_start=2.0, interval_end=5.0)
    pdf2 = PolynomialPDF(power=3, interval_start=2.0, interval_end=5.0)

    for heuristic in ("balance", "power"):
        estimate = estimate_multiple_importance_sampling(100, pdf1, pdf2, heuristic, make_rng(42))
        assert math.isfinite(estimate)

