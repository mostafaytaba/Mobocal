from app.scrapers.matching.normalize import canonical_key, normalize_name


def test_brand_and_noise_removed():
    assert normalize_name("Samsung Galaxy S25 Ultra 5G", "samsung") == "galaxy s25 ultra"


def test_pro_max_ultra_are_preserved():
    assert normalize_name("iPhone 15 Pro Max") == "iphone 15 pro max"
    assert normalize_name("Galaxy S24 Ultra") == "galaxy s24 ultra"


def test_plus_is_not_lost():
    pro = normalize_name("Redmi Note 13 Pro")
    pro_plus = normalize_name("Redmi Note 13 Pro+")
    assert pro == "redmi note 13 pro"
    assert pro_plus == "redmi note 13 pro plus"
    assert pro != pro_plus


def test_persian_digits_are_converted():
    assert normalize_name("پیکسل ۷a") == normalize_name("پیکسل 7a")


def test_parentheses_and_punctuation_removed():
    assert normalize_name("Nothing Phone (2)") == "nothing phone"


def test_canonical_key_is_stable():
    assert canonical_key("Samsung", "Galaxy S24 Ultra") == "samsung|galaxy-s24-ultra"
