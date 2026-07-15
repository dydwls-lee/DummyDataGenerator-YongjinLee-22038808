"""Direct JSON-array storage access, per docs/SCHEMA.md §4 (storage format
contract): each file holds exactly one top-level JSON array, missing files
are treated as empty arrays, and existing records are never overwritten.

This module intentionally talks to the plain JSON files rather than
`data-persistence`'s Repository, since that module is implemented
independently (see this module's docs/PRD.md).
"""
from __future__ import annotations

import json
from pathlib import Path


class JsonArrayStore:
    """Read/append access to a single JSON-array file."""

    def __init__(self, path: Path | str):
        self.path = Path(path)

    def load(self) -> list[dict]:
        if not self.path.exists():
            return []
        with self.path.open("r", encoding="utf-8") as f:
            return json.load(f)

    def append(self, new_records: list[dict]) -> None:
        if not new_records:
            return
        records = self.load()
        records.extend(new_records)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("w", encoding="utf-8") as f:
            json.dump(records, f, ensure_ascii=False, indent=2)
            f.write("\n")
