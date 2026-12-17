"""Deterministic seeds for DEMO data. Never use built-in hash()."""

import random
import zlib


def seed_for(*parts: str) -> int:
    return zlib.crc32("|".join(parts).encode("utf-8"))


def rng_for(*parts: str) -> random.Random:
    return random.Random(seed_for(*parts))
