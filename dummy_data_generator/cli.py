"""Console entry point: generates dummy Sample/Order data and appends it to
the JSON store used by the rest of the system (data/samples.json,
data/orders.json), per docs/PRD.md.
"""
from __future__ import annotations

import argparse
import random
from pathlib import Path

from dummy_data_generator.generators import generate_orders, generate_samples
from dummy_data_generator.storage import JsonArrayStore

DEFAULT_SAMPLE_COUNT = 10
DEFAULT_ORDER_COUNT = 10
DEFAULT_DATA_DIR = "data"


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate dummy Sample/Order data for the sample order "
        "management system and append it to the shared JSON data store."
    )
    parser.add_argument(
        "--samples",
        type=int,
        default=DEFAULT_SAMPLE_COUNT,
        help=f"number of dummy Sample records to generate (default: {DEFAULT_SAMPLE_COUNT})",
    )
    parser.add_argument(
        "--orders",
        type=int,
        default=DEFAULT_ORDER_COUNT,
        help=f"number of dummy Order records to generate (default: {DEFAULT_ORDER_COUNT})",
    )
    parser.add_argument(
        "--data-dir",
        default=DEFAULT_DATA_DIR,
        help=f"directory containing samples.json/orders.json (default: {DEFAULT_DATA_DIR})",
    )
    return parser


def run(
    samples_count: int,
    orders_count: int,
    data_dir: Path | str,
    rng: random.Random | None = None,
    strict: bool = False,
) -> dict:
    """Generate dummy data and append it to samples.json/orders.json.

    Returns a summary dict: {"samples_created": int, "orders_created": int}.
    If `orders_count` > 0 but no Sample exists (neither pre-existing nor
    newly generated in this run), order generation is skipped unless
    `strict=True`, in which case a ValueError is raised.
    """
    rng = rng or random.Random()
    data_dir = Path(data_dir)
    sample_store = JsonArrayStore(data_dir / "samples.json")
    order_store = JsonArrayStore(data_dir / "orders.json")

    existing_samples = sample_store.load()
    existing_sample_ids = {s["id"] for s in existing_samples}

    new_samples = generate_samples(
        count=samples_count, existing_ids=existing_sample_ids, rng=rng
    )
    sample_store.append(new_samples)

    available_sample_ids = list(existing_sample_ids) + [s["id"] for s in new_samples]

    orders_created = 0
    if orders_count > 0:
        if not available_sample_ids:
            if strict:
                raise ValueError(
                    "cannot generate Orders: no Sample exists yet "
                    "(generate at least one Sample first)"
                )
        else:
            existing_orders = order_store.load()
            existing_order_ids = {o["orderId"] for o in existing_orders}
            new_orders = generate_orders(
                count=orders_count,
                sample_ids=available_sample_ids,
                existing_order_ids=existing_order_ids,
                rng=rng,
            )
            order_store.append(new_orders)
            orders_created = len(new_orders)

    return {"samples_created": len(new_samples), "orders_created": orders_created}


def main(argv: list[str] | None = None) -> int:
    args = build_arg_parser().parse_args(argv)
    summary = run(
        samples_count=args.samples,
        orders_count=args.orders,
        data_dir=args.data_dir,
    )
    print(
        f"Sample {summary['samples_created']}건, "
        f"Order {summary['orders_created']}건을 "
        f"'{args.data_dir}'에 추가했습니다."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
