"""Single source for the product name. Edited only in brand.json."""

import json
from functools import lru_cache
from pathlib import Path

_BRAND_PATH = Path(__file__).with_name("brand.json")


@lru_cache(maxsize=1)
def load_brand() -> dict:
    with _BRAND_PATH.open("r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict) or not data.get("name"):
        raise RuntimeError(f"Invalid brand config: {_BRAND_PATH}")
    return data


def brand_name() -> str:
    return load_brand()["name"]
