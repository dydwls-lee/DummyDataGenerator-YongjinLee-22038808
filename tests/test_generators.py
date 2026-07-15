import datetime as dt
import random

import pytest

from dummy_data_generator.generators import (
    ORDER_STATUSES,
    generate_orders,
    generate_samples,
)


def test_generate_samples_returns_requested_count():
    samples = generate_samples(count=10, existing_ids=set(), rng=random.Random(1))
    assert len(samples) == 10


def test_generate_samples_have_unique_non_colliding_ids():
    existing = {"S-001"}
    samples = generate_samples(count=5, existing_ids=existing, rng=random.Random(1))
    ids = [s["id"] for s in samples]
    assert len(set(ids)) == len(ids)
    assert existing.isdisjoint(ids)


def test_generate_samples_fields_within_documented_ranges():
    samples = generate_samples(count=50, existing_ids=set(), rng=random.Random(42))
    for s in samples:
        assert set(s.keys()) == {"id", "name", "avgProductionTime", "yield", "stock"}
        assert 0.2 <= s["avgProductionTime"] <= 1.0
        assert 0.7 <= s["yield"] <= 0.99
        assert 0 <= s["stock"] <= 1000
        assert isinstance(s["stock"], int)


def test_generate_samples_includes_at_least_one_zero_stock_case():
    samples = generate_samples(count=20, existing_ids=set(), rng=random.Random(7))
    assert any(s["stock"] == 0 for s in samples)


def test_generate_orders_returns_requested_count():
    orders = generate_orders(
        count=10,
        sample_ids=["S-001", "S-002"],
        existing_order_ids=set(),
        rng=random.Random(1),
    )
    assert len(orders) == 10


def test_generate_orders_reference_existing_sample_ids_only():
    sample_ids = ["S-001", "S-002", "S-003"]
    orders = generate_orders(
        count=30,
        sample_ids=sample_ids,
        existing_order_ids=set(),
        rng=random.Random(3),
    )
    assert all(o["sampleId"] in sample_ids for o in orders)


def test_generate_orders_have_unique_non_colliding_order_ids():
    existing = {"ORD-20260715-0001"}
    orders = generate_orders(
        count=15,
        sample_ids=["S-001"],
        existing_order_ids=existing,
        rng=random.Random(5),
    )
    order_ids = [o["orderId"] for o in orders]
    assert len(set(order_ids)) == len(order_ids)
    assert existing.isdisjoint(order_ids)


def test_generate_orders_include_every_status_at_least_once_when_count_is_sufficient():
    orders = generate_orders(
        count=10,
        sample_ids=["S-001"],
        existing_order_ids=set(),
        rng=random.Random(9),
    )
    statuses = {o["status"] for o in orders}
    assert statuses == set(ORDER_STATUSES)


def test_generate_orders_fields_are_well_formed():
    orders = generate_orders(
        count=10,
        sample_ids=["S-001"],
        existing_order_ids=set(),
        rng=random.Random(11),
    )
    for o in orders:
        assert set(o.keys()) == {
            "orderId",
            "sampleId",
            "customerName",
            "quantity",
            "status",
            "createdAt",
        }
        assert 1 <= o["quantity"] <= 500
        assert o["status"] in ORDER_STATUSES
        # createdAt must be a valid ISO 8601 datetime string
        dt.datetime.fromisoformat(o["createdAt"])


def test_generate_orders_raises_when_no_sample_ids_available():
    with pytest.raises(ValueError):
        generate_orders(
            count=5, sample_ids=[], existing_order_ids=set(), rng=random.Random(1)
        )
