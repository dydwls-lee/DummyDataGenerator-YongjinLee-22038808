"""Dummy Sample/Order record generation, per docs/PRD.md and docs/SCHEMA.md.

Randomness is always taken through an injected `random.Random` instance so
callers (and tests) can produce fully deterministic sequences.
"""
from __future__ import annotations

import datetime as dt
import random
from typing import Iterable, Sequence

from dummy_data_generator.catalog import CUSTOMER_NAMES, SAMPLE_NAMES
from dummy_data_generator.ids import OrderIdAllocator, generate_sample_ids

ORDER_STATUSES: tuple[str, ...] = (
    "RESERVED",
    "REJECTED",
    "PRODUCING",
    "CONFIRMED",
    "RELEASE",
)

_AVG_PRODUCTION_TIME_RANGE = (0.2, 1.0)
_YIELD_RANGE = (0.7, 0.99)
_STOCK_RANGE = (0, 1000)
_QUANTITY_RANGE = (1, 500)
_ORDER_LOOKBACK_DAYS = 30
_ZERO_STOCK_MIN_COUNT = 5


def generate_samples(
    count: int,
    existing_ids: Iterable[str] = (),
    rng: random.Random | None = None,
) -> list[dict]:
    """Generate `count` dummy Sample records with non-colliding ids."""
    rng = rng or random.Random()
    ids = generate_sample_ids(existing_ids, count)

    zero_stock_index = rng.randrange(count) if count >= _ZERO_STOCK_MIN_COUNT else None

    samples = []
    for index, sample_id in enumerate(ids):
        stock = 0 if index == zero_stock_index else rng.randint(*_STOCK_RANGE)
        samples.append(
            {
                "id": sample_id,
                "name": rng.choice(SAMPLE_NAMES),
                "avgProductionTime": round(rng.uniform(*_AVG_PRODUCTION_TIME_RANGE), 2),
                "yield": round(rng.uniform(*_YIELD_RANGE), 2),
                "stock": stock,
            }
        )
    return samples


def _random_created_at(rng: random.Random, now: dt.datetime) -> dt.datetime:
    seconds_back = rng.randint(0, _ORDER_LOOKBACK_DAYS * 24 * 60 * 60)
    return now - dt.timedelta(seconds=seconds_back)


def _status_sequence(rng: random.Random, count: int) -> list[str]:
    """Statuses for a batch, guaranteeing each status appears once when possible."""
    if count >= len(ORDER_STATUSES):
        guaranteed = list(ORDER_STATUSES)
        rng.shuffle(guaranteed)
        remaining = [rng.choice(ORDER_STATUSES) for _ in range(count - len(guaranteed))]
        sequence = guaranteed + remaining
        rng.shuffle(sequence)
        return sequence
    return [rng.choice(ORDER_STATUSES) for _ in range(count)]


def generate_orders(
    count: int,
    sample_ids: Sequence[str],
    existing_order_ids: Iterable[str] = (),
    rng: random.Random | None = None,
    now: dt.datetime | None = None,
) -> list[dict]:
    """Generate `count` dummy Order records referencing existing sample_ids."""
    if not sample_ids:
        raise ValueError("sample_ids must contain at least one existing Sample id")

    rng = rng or random.Random()
    now = now or dt.datetime.now()
    allocator = OrderIdAllocator(existing_order_ids)
    statuses = _status_sequence(rng, count)

    orders = []
    for status in statuses:
        created_at = _random_created_at(rng, now)
        orders.append(
            {
                "orderId": allocator.next_id(created_at.date()),
                "sampleId": rng.choice(sample_ids),
                "customerName": rng.choice(CUSTOMER_NAMES),
                "quantity": rng.randint(*_QUANTITY_RANGE),
                "status": status,
                "createdAt": created_at.isoformat(timespec="seconds"),
            }
        )
    return orders
