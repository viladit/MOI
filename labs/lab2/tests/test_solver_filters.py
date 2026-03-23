from __future__ import annotations

import pytest

from labs.lab2.solver import SUPPORTED_METHODS, resolve_enabled_methods


def test_resolve_enabled_methods_returns_all_by_default() -> None:
    assert resolve_enabled_methods(SUPPORTED_METHODS) == SUPPORTED_METHODS


def test_resolve_enabled_methods_can_include_single_method() -> None:
    assert resolve_enabled_methods(
        SUPPORTED_METHODS,
        include_methods=("russian_roulette",),
    ) == ("russian_roulette",)


def test_resolve_enabled_methods_can_exclude_method() -> None:
    resolved = resolve_enabled_methods(
        SUPPORTED_METHODS,
        exclude_methods=("russian_roulette",),
    )
    assert "russian_roulette" not in resolved
    assert "basic_monte_carlo" in resolved


def test_resolve_enabled_methods_rejects_empty_result() -> None:
    with pytest.raises(ValueError, match="No methods left"):
        resolve_enabled_methods(
            ("russian_roulette",),
            exclude_methods=("russian_roulette",),
        )
