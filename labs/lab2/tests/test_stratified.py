from __future__ import annotations

import pytest

from common.random_utils import make_rng
from labs.lab2.monte_carlo_stratified import build_strata, estimate_stratified_monte_carlo


def test_stratified_steps_produce_different_partitioning() -> None:
    strata_step_1 = build_strata(2.0, 5.0, 1.0)
    strata_step_05 = build_strata(2.0, 5.0, 0.5)
    assert len(strata_step_1) == 3
    assert len(strata_step_05) == 6


def test_stratified_result_is_sum_of_strata_contributions() -> None:
    estimate = estimate_stratified_monte_carlo(2.0, 5.0, 100, 1.0, make_rng(42))
    contribution_sum = sum(stratum.contribution for stratum in estimate.strata)
    assert estimate.estimate == pytest.approx(contribution_sum)
