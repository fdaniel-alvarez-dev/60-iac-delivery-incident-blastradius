from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import tomllib


def load_toml(path: Path) -> dict[str, Any]:
    data = path.read_bytes()
    return tomllib.loads(data.decode("utf-8"))


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        items.append(json.loads(line))
    return items

