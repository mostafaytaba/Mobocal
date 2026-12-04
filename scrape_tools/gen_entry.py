"""Turn a scraper CSV (field,value) into a phones_catalog.py entry."""

import csv
import json
import pprint
import re
import sys

NUMERIC = {
    "display.size_in",
    "display.ppi",
    "display.refresh_hz",
    "display.brightness_nits",
    "display.touch_sampling_hz",
    "display.screen_to_body",
    "design.height_mm",
    "design.width_mm",
    "design.thickness_mm",
    "design.weight_g",
    "hardware.max_clock_mhz",
    "hardware.lithography_nm",
    "hardware.gpu.shading_units",
    "hardware.gpu.gpu_clock_mhz",
    "memory.memory_clock_mhz",
    "memory.channels",
    "battery.capacity_mah",
    "battery.max_charge_w",
    "camera.matrix_mp",
}
LIST_KEYS = {
    "display.features",
    "camera.features",
    "camera.lenses",
    "network.wifi_features",
    "network.usb_features",
    "other.sensors",
}
COLOR_KEYS = {"design.colors", "other.colors"}
META = {
    "id",
    "slug",
    "name",
    "brand",
    "brand_slug",
    "category",
    "chip",
    "chip_slug",
    "release_date",
    "status",
    "data_status",
    "completeness",
    "variant",
    "image_url",
}


def coerce(key, value):
    if key.startswith(("benchmarks.", "scores.")) or key in NUMERIC:
        if re.fullmatch(r"-?\d+", value):
            return int(value)
        if re.fullmatch(r"-?\d+\.\d+", value):
            return float(value)
    return value


def nested(flat):
    specs = {}
    for key, value in flat.items():
        if key in META:
            continue
        value = coerce(key, value)
        if key in LIST_KEYS:
            value = [part.strip() for part in value.split(" | ")]
        elif key in COLOR_KEYS:
            value = [part.strip() for part in value.split(", ")]
        parts = key.split(".")
        cursor = specs
        for part in parts[:-1]:
            cursor = cursor.setdefault(part, {})
        cursor[parts[-1]] = value
    return specs


def main(path, out_json=None):
    rows = list(csv.reader(open(path, encoding="utf-8-sig")))
    flat = dict(rows[1:])
    specs = nested(flat)
    hardware = specs.get("hardware", {})
    gpu = hardware.get("gpu", {})
    variant = flat.get("variant", "")
    ram = re.search(r"ram=(\d+)GB", variant)
    storage = re.search(r"storage=(\d+)", variant)
    storage_gb = None
    if storage:
        raw = storage.group(1)
        storage_gb = int(raw) * 1024 if "TB" in variant else int(raw)

    chip_specs = {
        "full_name": hardware.get("chipset"),
        "lithography_nm": hardware.get("lithography_nm"),
        "process": f"{hardware.get('lithography_nm')} nm ({hardware.get('manufacturing')})",
        "cpu_cores": hardware.get("cpu_cores"),
        "architecture": hardware.get("architecture"),
        "l3_cache": hardware.get("l3_cache"),
        "npu": hardware.get("npu"),
        "gpu": gpu,
    }
    name = flat["name"]
    entry = {
        "slug": flat["slug"],
        "name": name,
        "brand": {"slug": flat["brand_slug"], "name": flat["brand"]},
        "chip": {
            "slug": flat["chip_slug"],
            "name": flat["chip"],
            "brand_slug": "qualcomm" if "Qualcomm" in (hardware.get("chipset") or "") else None,
            "brand_name": "Qualcomm" if "Qualcomm" in (hardware.get("chipset") or "") else None,
            "specs": chip_specs,
        },
        "release_date": flat["release_date"],
        "ram_gb": int(ram.group(1)) if ram else None,
        "storage_gb": storage_gb,
        "image_url": flat.get("image_url") or None,
        "specs": specs,
    }
    if out_json:
        with open(out_json, "w", encoding="utf-8") as handle:
            json.dump(entry, handle, ensure_ascii=False, indent=2)
        print(f"wrote {out_json}")
    else:
        print("PHONE_ENTRY = " + pprint.pformat(entry, width=110, sort_dicts=False))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
