import json

from dummy_data_generator.storage import JsonArrayStore


def test_load_returns_empty_list_when_file_does_not_exist(tmp_path):
    store = JsonArrayStore(tmp_path / "samples.json")
    assert store.load() == []


def test_append_creates_file_with_new_records_when_missing(tmp_path):
    path = tmp_path / "samples.json"
    store = JsonArrayStore(path)
    store.append([{"id": "S-001"}])
    assert json.loads(path.read_text(encoding="utf-8")) == [{"id": "S-001"}]


def test_append_preserves_existing_records_without_truncating(tmp_path):
    path = tmp_path / "orders.json"
    path.write_text(json.dumps([{"orderId": "ORD-20260101-0001"}]), encoding="utf-8")
    store = JsonArrayStore(path)

    store.append([{"orderId": "ORD-20260715-0001"}])

    saved = json.loads(path.read_text(encoding="utf-8"))
    assert saved == [
        {"orderId": "ORD-20260101-0001"},
        {"orderId": "ORD-20260715-0001"},
    ]


def test_append_with_empty_list_does_not_change_existing_file(tmp_path):
    path = tmp_path / "samples.json"
    path.write_text(json.dumps([{"id": "S-001"}]), encoding="utf-8")
    store = JsonArrayStore(path)

    store.append([])

    assert json.loads(path.read_text(encoding="utf-8")) == [{"id": "S-001"}]


def test_load_supports_non_ascii_content(tmp_path):
    path = tmp_path / "samples.json"
    store = JsonArrayStore(path)
    store.append([{"name": "실리콘 웨이퍼"}])
    assert store.load() == [{"name": "실리콘 웨이퍼"}]
