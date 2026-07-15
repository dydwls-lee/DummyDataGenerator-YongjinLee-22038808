from dummy_data_generator.ids import generate_sample_ids, OrderIdAllocator
import datetime as dt


def test_generate_sample_ids_starts_from_001_when_no_existing_ids():
    ids = generate_sample_ids(existing_ids=set(), count=3)
    assert ids == ["S-001", "S-002", "S-003"]


def test_generate_sample_ids_continues_after_max_existing_id():
    ids = generate_sample_ids(existing_ids={"S-001", "S-005", "S-003"}, count=2)
    assert ids == ["S-006", "S-007"]


def test_generate_sample_ids_never_collides_with_existing():
    existing = {"S-001", "S-002", "S-003"}
    ids = generate_sample_ids(existing_ids=existing, count=5)
    assert existing.isdisjoint(ids)
    assert len(set(ids)) == len(ids)


def test_generate_sample_ids_ignores_malformed_existing_ids():
    ids = generate_sample_ids(existing_ids={"weird", "S-abc", "S-010"}, count=1)
    assert ids == ["S-011"]


def test_order_id_allocator_produces_unique_ids_for_same_date():
    allocator = OrderIdAllocator(existing_order_ids=set())
    date = dt.date(2026, 7, 15)
    first = allocator.next_id(date)
    second = allocator.next_id(date)
    assert first == "ORD-20260715-0001"
    assert second == "ORD-20260715-0002"


def test_order_id_allocator_avoids_existing_ids_on_same_date():
    allocator = OrderIdAllocator(existing_order_ids={"ORD-20260715-0001"})
    date = dt.date(2026, 7, 15)
    next_id = allocator.next_id(date)
    assert next_id == "ORD-20260715-0002"


def test_order_id_allocator_tracks_separate_counters_per_date():
    allocator = OrderIdAllocator(existing_order_ids=set())
    d1 = dt.date(2026, 7, 15)
    d2 = dt.date(2026, 7, 16)
    assert allocator.next_id(d1) == "ORD-20260715-0001"
    assert allocator.next_id(d2) == "ORD-20260716-0001"
    assert allocator.next_id(d1) == "ORD-20260715-0002"


def test_order_id_allocator_never_repeats_ids():
    allocator = OrderIdAllocator(existing_order_ids=set())
    date = dt.date(2026, 7, 15)
    generated = [allocator.next_id(date) for _ in range(5)]
    assert len(set(generated)) == 5
