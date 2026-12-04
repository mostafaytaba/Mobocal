import re
import unicodedata

NOISE = {"5g", "4g", "lte", "global", "dual", "sim", "edition", "version"}

PERSIAN_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")


def normalize_name(name: str, brand: str | None = None) -> str:
    """نرمال‌سازی نام دستگاه (بخش ۱۸.۳): pro/max/plus/ultra/fe/mini حذف نمی‌شوند."""
    text = name.translate(PERSIAN_DIGITS)
    text = unicodedata.normalize("NFKC", text).lower()
    text = re.sub(r"\(.*?\)", " ", text)
    text = text.replace("+", " plus ")
    text = re.sub(r"[^a-z0-9\u0600-\u06ff ]", " ", text)
    if brand:
        text = text.replace(brand.lower(), " ")
    tokens = [token for token in text.split() if token not in NOISE]
    return " ".join(tokens)


def canonical_key(brand: str, name: str) -> str:
    return f"{brand.strip().lower()}|{normalize_name(name, brand).replace(' ', '-')}"
