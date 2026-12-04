"""Data ingestion scope (docs section 19.1): smartphones only, known brands, 2019+."""

SEED_SCOPE = {
    "category": "smartphone",
    "min_release_year": 2019,
    "brands": [
        "samsung", "apple", "xiaomi", "redmi", "poco", "google", "oneplus",
        "oppo", "vivo", "realme", "honor", "huawei", "motorola", "nothing",
        "sony", "asus", "nokia", "hmd", "infinix", "tecno",
    ],
    "exclude_types": {"tablet", "watch", "pda", "feature_phone"},
}


def in_scope(rec: dict) -> bool:
    return (
        rec.get("type") == SEED_SCOPE["category"]
        and (rec.get("brand") or "").lower() in SEED_SCOPE["brands"]
        and (rec.get("release_year") or 0) >= SEED_SCOPE["min_release_year"]
    )
