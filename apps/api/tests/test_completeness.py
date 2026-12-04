from app.modules.catalog.service import compute_completeness, flatten_specs

SCHEMA = {
    "required": ["display.size_in", "battery.capacity_mah", "memory.ram_gb"],
    "properties": {},
}


def test_flatten_specs():
    flat = flatten_specs({"display": {"size_in": 6.8}, "battery": {"capacity_mah": 5000}})
    assert flat == {"display.size_in": 6.8, "battery.capacity_mah": 5000}


def test_completeness_full():
    specs = {
        "display": {"size_in": 6.8},
        "battery": {"capacity_mah": 5000},
        "memory": {"ram_gb": 12},
    }
    assert compute_completeness(specs, SCHEMA) == 1.0


def test_completeness_partial():
    specs = {"display": {"size_in": 6.8}, "battery": {"capacity_mah": 5000}}
    assert compute_completeness(specs, SCHEMA) == round(2 / 3, 4)


def test_completeness_without_schema_is_zero():
    assert compute_completeness({"display": {"size_in": 6.8}}, None) == 0.0
