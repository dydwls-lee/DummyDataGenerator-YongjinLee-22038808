import json

import pytest

from dummy_data_generator.cli import build_arg_parser, run


def test_build_arg_parser_defaults():
    args = build_arg_parser().parse_args([])
    assert args.samples == 10
    assert args.orders == 10
    assert args.data_dir == "data"


def test_build_arg_parser_accepts_overrides():
    args = build_arg_parser().parse_args(
        ["--samples", "3", "--orders", "7", "--data-dir", "custom"]
    )
    assert args.samples == 3
    assert args.orders == 7
    assert args.data_dir == "custom"


def test_run_creates_samples_and_orders_files(tmp_path):
    summary = run(samples_count=5, orders_count=5, data_dir=tmp_path)

    samples = json.loads((tmp_path / "samples.json").read_text(encoding="utf-8"))
    orders = json.loads((tmp_path / "orders.json").read_text(encoding="utf-8"))

    assert len(samples) == 5
    assert len(orders) == 5
    assert summary == {"samples_created": 5, "orders_created": 5}

    sample_ids = {s["id"] for s in samples}
    assert all(o["sampleId"] in sample_ids for o in orders)


def test_run_appends_to_existing_store_without_overwriting(tmp_path):
    (tmp_path / "samples.json").write_text(
        json.dumps([{"id": "S-001", "name": "old", "avgProductionTime": 0.5,
                      "yield": 0.9, "stock": 100}]),
        encoding="utf-8",
    )
    (tmp_path / "orders.json").write_text(
        json.dumps([{"orderId": "ORD-20260101-0001", "sampleId": "S-001",
                      "customerName": "old", "quantity": 10,
                      "status": "RESERVED", "createdAt": "2026-01-01T00:00:00"}]),
        encoding="utf-8",
    )

    run(samples_count=2, orders_count=2, data_dir=tmp_path)

    samples = json.loads((tmp_path / "samples.json").read_text(encoding="utf-8"))
    orders = json.loads((tmp_path / "orders.json").read_text(encoding="utf-8"))

    assert len(samples) == 3
    assert samples[0]["id"] == "S-001"
    assert len(orders) == 3
    assert orders[0]["orderId"] == "ORD-20260101-0001"

    # new orders may also reference the pre-existing sample; all sampleIds
    # must resolve to a sample present in the store after the run.
    sample_ids = {s["id"] for s in samples}
    assert all(o["sampleId"] in sample_ids for o in orders)


def test_run_uses_newly_generated_samples_when_store_starts_empty(tmp_path):
    run(samples_count=0, orders_count=3, data_dir=tmp_path)
    # No samples requested and none pre-existing: nothing valid to reference.
    orders_path = tmp_path / "orders.json"
    assert not orders_path.exists() or json.loads(orders_path.read_text()) == []


def test_run_raises_when_orders_requested_but_no_samples_available(tmp_path):
    with pytest.raises(ValueError):
        run(samples_count=0, orders_count=3, data_dir=tmp_path, strict=True)
