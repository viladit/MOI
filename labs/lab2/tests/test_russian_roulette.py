from __future__ import annotations

import math

from common.random_utils import make_rng
from labs.lab2.monte_carlo_russian_roulette import estimate_russian_roulette


class StubRNG:
    """Minimal deterministic RNG for Russian roulette tests."""

    def __init__(self) -> None:
        self.uniform_values = iter([2.0, 3.0])
        self.random_values = iter([0.4, 0.9])

    def uniform(self, _a: float, _b: float) -> float:
        return next(self.uniform_values)

    def random(self) -> float:
        return next(self.random_values)


def test_russian_roulette_applies_survival_weight() -> None:
    estimate = estimate_russian_roulette(2.0, 5.0, 2, 0.5, StubRNG())
    assert estimate == 12.0


def test_russian_roulette_runs_for_all_required_probabilities() -> None:
    for survival_probability in (0.5, 0.75, 0.95):
        estimate = estimate_russian_roulette(2.0, 5.0, 100, survival_probability, make_rng(42))
        assert math.isfinite(estimate)

