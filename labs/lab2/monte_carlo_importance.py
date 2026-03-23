from __future__ import annotations

import random
from dataclasses import dataclass

from labs.lab2.analytic import integrand


def power_label(power: int) -> str:
    """Return a human-readable label for x^power."""

    return "x" if power == 1 else f"x^{power}"


@dataclass(frozen=True)
class PolynomialPDF:
    """Normalized pdf proportional to x^power on [a, b]."""

    power: int
    interval_start: float
    interval_end: float

    def __post_init__(self) -> None:
        if self.power < 1:
            raise ValueError("power must be >= 1.")
        if self.interval_end <= self.interval_start:
            raise ValueError("Integration interval must satisfy a < b.")

    @property
    def antiderivative_power(self) -> int:
        return self.power + 1

    @property
    def normalization_constant(self) -> float:
        denominator = self.interval_end ** self.antiderivative_power - self.interval_start ** self.antiderivative_power
        return self.antiderivative_power / denominator

    def pdf(self, x: float) -> float:
        if x < self.interval_start or x > self.interval_end:
            return 0.0
        return self.normalization_constant * (x**self.power)

    def sample(self, rng: random.Random) -> float:
        u = rng.random()
        left = self.interval_start ** self.antiderivative_power
        right = self.interval_end ** self.antiderivative_power
        return (left + u * (right - left)) ** (1.0 / self.antiderivative_power)

    @property
    def variant_label(self) -> str:
        return f"p(x)={power_label(self.power)}"


def estimate_importance_sampling(
    sample_count: int,
    pdf: PolynomialPDF,
    rng: random.Random,
) -> float:
    """Estimate the integral using importance sampling with one pdf."""

    if sample_count <= 0:
        raise ValueError("sample_count must be positive.")

    total = 0.0
    for _ in range(sample_count):
        x = pdf.sample(rng)
        pdf_value = pdf.pdf(x)
        if pdf_value <= 0.0:
            raise ZeroDivisionError("Importance sampling pdf must stay positive on sampled points.")
        total += integrand(x) / pdf_value
    return total / sample_count

