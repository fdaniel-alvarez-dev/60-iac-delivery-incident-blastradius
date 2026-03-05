from __future__ import annotations

import json
import urllib.request
from typing import Any


def get_json(url: str, bearer_token: str | None = None, timeout_s: float = 10.0) -> dict[str, Any]:
    """
    Minimal HTTP JSON client for optional live integrations (Airflow/Kubeflow/MLflow).
    Standard library only; caller must provide auth explicitly.
    """
    req = urllib.request.Request(url)
    req.add_header("Accept", "application/json")
    if bearer_token:
        req.add_header("Authorization", f"Bearer {bearer_token}")

    with urllib.request.urlopen(req, timeout=timeout_s) as resp:  # noqa: S310 (controlled via explicit flags)
        data = resp.read()
    return json.loads(data.decode("utf-8"))

