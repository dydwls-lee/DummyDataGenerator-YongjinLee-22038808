"""ID generation helpers for dummy Sample/Order records.

Keeps generated IDs non-colliding with whatever already exists in the
target data store, per docs/SCHEMA.md (S-NNN, ORD-YYYYMMDD-NNNN).
"""
from __future__ import annotations

import re
from collections import defaultdict
from typing import Iterable

_SAMPLE_ID_PATTERN = re.compile(r"^S-(\d+)$")
_ORDER_ID_PATTERN = re.compile(r"^ORD-(\d{8})-(\d+)$")


def _max_sample_sequence(existing_ids: Iterable[str]) -> int:
    max_seq = 0
    for sample_id in existing_ids:
        match = _SAMPLE_ID_PATTERN.match(sample_id)
        if match:
            max_seq = max(max_seq, int(match.group(1)))
    return max_seq


def generate_sample_ids(existing_ids: Iterable[str], count: int) -> list[str]:
    """Return `count` new S-NNN ids that do not collide with existing_ids."""
    next_seq = _max_sample_sequence(existing_ids) + 1
    return [f"S-{seq:03d}" for seq in range(next_seq, next_seq + count)]


class OrderIdAllocator:
    """Allocates unique ORD-YYYYMMDD-NNNN ids, per-date sequential counters."""

    def __init__(self, existing_order_ids: Iterable[str] = ()):
        self._existing = set(existing_order_ids)
        self._next_seq_by_date: dict[str, int] = defaultdict(lambda: 1)
        for order_id in self._existing:
            match = _ORDER_ID_PATTERN.match(order_id)
            if match:
                date_key, seq = match.group(1), int(match.group(2))
                self._next_seq_by_date[date_key] = max(
                    self._next_seq_by_date[date_key], seq + 1
                )

    def next_id(self, date) -> str:
        date_key = date.strftime("%Y%m%d")
        while True:
            seq = self._next_seq_by_date[date_key]
            self._next_seq_by_date[date_key] = seq + 1
            candidate = f"ORD-{date_key}-{seq:04d}"
            if candidate not in self._existing:
                self._existing.add(candidate)
                return candidate
