from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class IntegrationConfig:
    """Configuration for laboratory work 2."""

    interval_start: float
    interval_end: float
    enabled_methods: tuple[str, ...]
    sample_sizes: tuple[int, ...]
    stratified_steps: tuple[float, ...]
    importance_powers: tuple[int, ...]
    mis_powers: tuple[int, int]
    mis_heuristics: tuple[str, ...]
    russian_roulette_survival_probabilities: tuple[float, ...]


@dataclass(frozen=True)
class IntegrationResultRow:
    """One row in the final report table."""

    method: str
    variant: str
    N: int
    estimated_integral: float
    true_integral: float
    abs_error: float
    estimated_error: float


@dataclass(frozen=True)
class StratumContribution:
    """Per-stratum contribution for stratified Monte Carlo."""

    start: float
    end: float
    sample_count: int
    mean_value: float
    contribution: float


@dataclass(frozen=True)
class StratifiedEstimate:
    """Result of stratified integration including per-stratum details."""

    estimate: float
    strata: tuple[StratumContribution, ...]


@dataclass(frozen=True)
class Lab2Report:
    """Complete report for laboratory work 2."""

    config: IntegrationConfig
    true_integral: float
    results: tuple[IntegrationResultRow, ...]
    repeats: int = 1
