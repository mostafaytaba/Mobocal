"""Phone catalog - the single source of truth for specs, scores and benchmarks.

Each phone is a JSON file in ``app/db/data/`` produced by the NanoReview scraper
and ``scrape_tools/gen_entry.py``. To add a phone, drop the JSON file in that
folder and run ``upsert_phones`` (see ``docs/adding-phones.md``).

``specs`` follows NanoReview's structure, which is what the UI reads. Scores
(0-100) live in ``specs["scores"]`` and benchmarks in ``specs["benchmarks"]``
so a new phone can be added without touching frontend code.

Data source: nanoreview.net
"""

import json
from pathlib import Path
from typing import Any

DATA_DIR = Path(__file__).resolve().parent / "data"


def _load_phones() -> list[dict[str, Any]]:
    phones: list[dict[str, Any]] = []
    for path in sorted(DATA_DIR.glob("*.json")):
        with path.open(encoding="utf-8") as handle:
            phones.append(json.load(handle))
    return phones


PHONES: list[dict[str, Any]] = _load_phones()


def phone_by_slug(slug: str) -> dict[str, Any] | None:
    for phone in PHONES:
        if phone["slug"] == slug:
            return phone
    return None
