from __future__ import annotations

import hashlib
import random


def derive_seed(base_seed: int | None, *parts: object) -> int | None:
    """Build a stable child seed from a base seed and textual parts."""

    if base_seed is None:
        return None
    payload = "::".join([str(base_seed), *(str(part) for part in parts)]).encode("utf-8")
    digest = hashlib.sha256(payload).digest()
    return int.from_bytes(digest[:8], "big")


def make_rng(seed: int | None = None) -> random.Random:
    """Create a reproducible pseudo-random generator."""

    return random.Random(seed)


def make_child_rng(base_seed: int | None, *parts: object) -> random.Random:
    """Create a deterministic child generator for one experiment branch."""

    return make_rng(derive_seed(base_seed, *parts))

