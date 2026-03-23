from __future__ import annotations

import random
from typing import Literal

from labs.lab2.analytic import integrand
from labs.lab2.monte_carlo_importance import PolynomialPDF, power_label

HeuristicName = Literal["balance", "power"]


def compute_mis_weights(
    x: float,
    pdf1: PolynomialPDF,
    pdf2: PolynomialPDF,
    heuristic: HeuristicName,
) -> tuple[float, float]:
    """Compute MIS weights for one sample point."""

    value1 = pdf1.pdf(x)
    value2 = pdf2.pdf(x)
    if heuristic == "balance":
        denominator = value1 + value2
        return (value1 / denominator, value2 / denominator)
    if heuristic == "power":
        value1_sq = value1 * value1
        value2_sq = value2 * value2
        denominator = value1_sq + value2_sq
        return (value1_sq / denominator, value2_sq / denominator)
    raise ValueError(f"Unsupported MIS heuristic: {heuristic}")


def estimate_multiple_importance_sampling(
    sample_count: int,
    pdf1: PolynomialPDF,
    pdf2: PolynomialPDF,
    heuristic: HeuristicName,
    rng: random.Random,
) -> float:
    """Estimate the integral using two proposal distributions and MIS weights."""

    if sample_count <= 1:
        raise ValueError("sample_count must be greater than 1 for MIS.")

    sample_count_1 = sample_count // 2
    sample_count_2 = sample_count - sample_count_1

    total_1 = 0.0
    for _ in range(sample_count_1):
        x = pdf1.sample(rng)
        w1, _ = compute_mis_weights(x, pdf1, pdf2, heuristic)
        total_1 += integrand(x) * w1 / pdf1.pdf(x)

    total_2 = 0.0
    for _ in range(sample_count_2):
        x = pdf2.sample(rng)
        _, w2 = compute_mis_weights(x, pdf1, pdf2, heuristic)
        total_2 += integrand(x) * w2 / pdf2.pdf(x)

    return total_1 / sample_count_1 + total_2 / sample_count_2


def mis_variant_label(pdf1: PolynomialPDF, pdf2: PolynomialPDF, heuristic: HeuristicName) -> str:
    """Return a readable label for one MIS variant."""

    return (
        f"{heuristic} heuristic: "
        f"p1(x)={power_label(pdf1.power)}, p2(x)={power_label(pdf2.power)}"
    )

