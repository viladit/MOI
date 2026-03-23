from __future__ import annotations

from common.random_utils import make_rng
from labs.lab2.monte_carlo_basic import estimate_basic_monte_carlo


def test_basic_monte_carlo_is_reproducible_for_fixed_seed() -> None:
    result_1 = estimate_basic_monte_carlo(2.0, 5.0, 100, make_rng(42))
    result_2 = estimate_basic_monte_carlo(2.0, 5.0, 100, make_rng(42))
    assert result_1 == result_2

