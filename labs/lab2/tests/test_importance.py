from __future__ import annotations

import math

from common.random_utils import make_rng
from labs.lab2.monte_carlo_importance import PolynomialPDF, estimate_importance_sampling


def test_polynomial_pdf_is_normalized() -> None:
    pdf = PolynomialPDF(power=2, interval_start=2.0, interval_end=5.0)
    integral = pdf.normalization_constant * (5.0**3 - 2.0**3) / 3.0
    assert math.isclose(integral, 1.0)


def test_importance_samples_stay_inside_interval() -> None:
    pdf = PolynomialPDF(power=3, interval_start=2.0, interval_end=5.0)
    rng = make_rng(42)
    samples = [pdf.sample(rng) for _ in range(100)]
    assert all(2.0 <= sample <= 5.0 for sample in samples)


def test_importance_sampling_works_for_all_required_powers() -> None:
    for power in (1, 2, 3):
        pdf = PolynomialPDF(power=power, interval_start=2.0, interval_end=5.0)
        estimate = estimate_importance_sampling(100, pdf, make_rng(42))
        assert math.isfinite(estimate)
        assert pdf.pdf(2.0) > 0.0

