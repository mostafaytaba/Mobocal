#!/usr/bin/env python3
"""
NanoReview -> your DB schema scraper
====================================
Scrapes https://nanoreview.net phone pages and writes each phone in the SAME
"field","value" CSV layout as your samsung-galaxy-s23-ultra.csv
(dotted keys: display.type, battery.capacity_mah, camera.selfie.aperture ...).

Recommended: single-phone pages (one phone per request, cleaner data).
Supports
  compare pages : https://nanoreview.net/en/phone-compare/<a>-vs-<b>   (2 phones / request)
  single pages  : https://nanoreview.net/en/phone/<slug>               (1 phone  / request)

Install (Windows):
  py -m pip install requests beautifulsoup4 lxml curl_cffi

Run:
  py nanoreview_scraper.py "https://nanoreview.net/en/phone/samsung-galaxy-s23-ultra" --out data --delay 3
  py nanoreview_scraper.py samsung-galaxy-s23-ultra samsung-galaxy-s24-ultra --out data   (slugs work too)
  py nanoreview_scraper.py urls.txt --out data

Output (in --out):
  <nanoreview-slug>.csv  one file per phone, same format as your sample (UTF-8 BOM, CRLF)
  phones.json            list of flat dicts (one per phone) - handy for bulk import
  raw/<slug>.json        every row that was scraped (section / sub / label / value)
  images/<slug>.jpg      product photo downloaded from NanoReview (self-hosted)
  report.txt             missing schema keys per phone

The CSV gets an extra `image_url` row pointing at the local copy
(`/phones/<slug>.jpg`), so the site never depends on NanoReview staying up.
Copy `images/*` into `apps/web/public/phones/` after scraping.
"""
import argparse
import csv
import hashlib
import json
import re
import sys
import time
from collections import Counter
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

from bs4 import BeautifulSoup

try:
    from curl_cffi import requests as http  # impersonates Chrome TLS (helps vs Cloudflare)
    IMPERSONATE = {"impersonate": "chrome"}
except ImportError:
    import requests as http
    IMPERSONATE = {}

HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"),
    "Accept-Language": "en-US,en;q=0.9",
}

# Keys of your DB schema (taken from your sample CSV) - defines column order + completeness
SCHEMA_KEYS = [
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
    "scores.display",
    "scores.camera",
    "scores.performance",
    "scores.gaming",
    "scores.battery",
    "scores.connectivity",
    "scores.overall",
    "battery.battery_type",
    "battery.bypass_charging",
    "battery.capacity_mah",
    "battery.fast_charging",
    "battery.full_charge_time",
    "battery.gaming",
    "battery.general",
    "battery.max_charge_w",
    "battery.replaceable",
    "battery.reverse_charging",
    "battery.standby",
    "battery.video",
    "battery.web",
    "battery.wireless_charging",
    "camera.features",
    "camera.flash",
    "camera.image_resolution",
    "camera.lenses",
    "camera.matrix_mp",
    "camera.selfie.aperture",
    "camera.selfie.autofocus",
    "camera.selfie.depth_sensor",
    "camera.selfie.focal_length",
    "camera.selfie.image_resolution",
    "camera.selfie.megapixels",
    "camera.selfie.pixel_size",
    "camera.selfie.sensor",
    "camera.selfie.sensor_size",
    "camera.selfie.stabilization",
    "camera.selfie.video_resolution",
    "camera.slow_motion",
    "camera.stabilization",
    "camera.standard.aperture",
    "camera.standard.autofocus",
    "camera.standard.focal_length",
    "camera.standard.image_resolution",
    "camera.standard.pixel_size",
    "camera.standard.sensor",
    "camera.standard.sensor_size",
    "camera.standard.stabilization",
    "camera.telephoto.aperture",
    "camera.telephoto.focal_length",
    "camera.telephoto.image_resolution",
    "camera.telephoto.pixel_size",
    "camera.telephoto.sensor",
    "camera.telephoto.sensor_size",
    "camera.telephoto.stabilization",
    "camera.ultrawide.aperture",
    "camera.ultrawide.focal_length",
    "camera.ultrawide.image_resolution",
    "camera.ultrawide.pixel_size",
    "camera.ultrawide.sensor",
    "camera.ultrawide.sensor_size",
    "camera.ultrawide.stabilization",
    "camera.video_1080p",
    "camera.video_4k",
    "camera.video_8k",
    "camera.widest_angle",
    "camera.zoom",
    "design.colors",
    "design.cooling",
    "design.fingerprint",
    "design.frame_material",
    "design.height_mm",
    "design.rear_material",
    "design.thickness_mm",
    "design.waterproof",
    "design.weight_g",
    "design.width_mm",
    "display.adaptive_refresh",
    "display.aspect_ratio",
    "display.brightness_nits",
    "display.features",
    "display.hdr",
    "display.ppi",
    "display.protection",
    "display.refresh_hz",
    "display.resolution",
    "display.screen_to_body",
    "display.size_in",
    "display.touch_sampling_hz",
    "display.type",
    "hardware.architecture",
    "hardware.chipset",
    "hardware.cpu_cores",
    "hardware.gpu.flops",
    "hardware.gpu.gpu_clock_mhz",
    "hardware.gpu.graphics",
    "hardware.gpu.shading_units",
    "hardware.l3_cache",
    "hardware.lithography_nm",
    "hardware.manufacturing",
    "hardware.max_clock_mhz",
    "hardware.npu",
    "memory.channels",
    "memory.memory_card",
    "memory.memory_clock_mhz",
    "memory.memory_type",
    "memory.ram_options",
    "memory.storage_size",
    "memory.storage_type",
    "network.bluetooth_features",
    "network.bluetooth_version",
    "network.displayport",
    "network.esim",
    "network.five_g",
    "network.gps",
    "network.hybrid_slot",
    "network.infrared",
    "network.lte_cat",
    "network.network_2g",
    "network.network_3g",
    "network.network_4g",
    "network.nfc",
    "network.sim_count",
    "network.sim_type",
    "network.usb_features",
    "network.usb_type",
    "network.usb_version",
    "network.wifi_features",
    "network.wifi_standard",
    "other.colors",
    "other.launch_price",
    "other.release_date",
    "software.os",
    "software.os_size",
    "software.os_updates",
    "software.rom",
    "software.security_updates",
    "sound.dolby_atmos",
    "sound.fm_radio",
    "sound.headphone_jack",
    "sound.max_loudness",
    "sound.speakers",
    "benchmarks.antutu_cpu",
    "benchmarks.antutu_gpu",
    "benchmarks.antutu_memory",
    "benchmarks.antutu_total",
    "benchmarks.antutu_ux",
    "benchmarks.dxo_bokeh",
    "benchmarks.dxo_generic",
    "benchmarks.dxo_photo",
    "benchmarks.dxo_preview",
    "benchmarks.dxo_selfie",
    "benchmarks.dxo_selfie_photo",
    "benchmarks.dxo_selfie_video",
    "benchmarks.dxo_video",
    "benchmarks.dxo_zoom",
    "benchmarks.gb6_gpu",
    "benchmarks.gb6_multi",
    "benchmarks.gb6_single",
]
MANAGED = {"id", "status", "data_status", "completeness"}  # not scraped

# ---------------------------------------------------------------- helpers
def clean(s) -> str:
    return re.sub(r"\s+", " ", str(s).replace("\xa0", " ")).strip()


def join(v):
    if v is None:
        return None
    return " | ".join(v) if isinstance(v, list) else v


def to_num(v, mode="first"):
    """'163.4 mm (6.43 inches)' -> 163.4 ; '903-1000 MHz' (mode=max) -> 1000"""
    if v is None:
        return None
    nums = re.findall(r"\d[\d,]*(?:\.\d+)?", join(v))
    if not nums:
        return None
    nums = [n.replace(",", "") for n in nums]
    pick = max(nums, key=float) if mode == "max" else nums[0]
    return float(pick) if "." in pick else int(pick)


def num_max(v):
    return to_num(v, "max")


def lens_join(v):
    if isinstance(v, list):
        v = [re.sub(r"^\d+\)\s*", "", x) for x in v]
    return join(v)


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def first_with_unit(v):
    """'256, 512, 1024 GB' -> '256 GB' (single-phone pages list all configs)"""
    s = join(v)
    m = re.match(r"^\s*(\d+(?:\s*,\s*\d+)*)\s*([A-Za-z]+)\s*$", s)
    if m:
        first = re.split(r"\s*,\s*", m.group(1))[0]
        return first + " " + m.group(2)
    return s


COMPACT_LENS = {
    "wide (main) lens": "standard", "main lens": "standard", "standard lens": "standard",
    "telephoto lens": "telephoto", "periscope telephoto lens": "telephoto",
    "ultra-wide lens": "ultrawide", "ultrawide lens": "ultrawide",
}


def parse_compact_lens(v):
    """Single-phone pages put a whole lens in one cell:
    ['200 MP', 'Aperture: f/1.7', 'Focal length: 23 mm', 'Sensor: 1/1.3"', 'Phase autofocus', 'Optical stabilization']"""
    out = {}
    for ln in (v if isinstance(v, list) else [v]):
        low = ln.lower()
        if re.fullmatch(r"\d+(?:\.\d+)?\s*mp", low):
            out["image_resolution"] = re.sub(r"(?i)\s*mp$", " MP", ln)
        elif low.startswith("aperture:"):
            out["aperture"] = ln.split(":", 1)[1].strip()
        elif low.startswith("focal length:"):
            out["focal_length"] = ln.split(":", 1)[1].strip()
        elif low.startswith("sensor:"):
            val = ln.split(":", 1)[1].strip()
            out["sensor_size" if re.match(r"\d+/", val) else "sensor"] = val
        elif low.startswith("pixel size:"):
            out["pixel_size"] = ln.split(":", 1)[1].strip()
        elif "autofocus" in low:
            out["autofocus"] = ln
        elif "stabilization" in low:
            out["stabilization"] = ln.split()[0].capitalize()
    return out


S, N, M, L = join, to_num, num_max, lens_join
F = first_with_unit

# ---------------------------------------------------------------- mapping rules
# section -> {nanoreview label (lowercase, no '*') : (db key, transform)}
RULES = {
    "display": {
        "type": ("display.type", S), "size": ("display.size_in", N),
        "resolution": ("display.resolution", S), "aspect ratio": ("display.aspect_ratio", S),
        "ppi": ("display.ppi", N), "refresh rate": ("display.refresh_hz", N),
        "adaptive refresh rate": ("display.adaptive_refresh", S),
        "max rated brightness": ("_bright1", N),
        "max rated brightness in hdr": ("_bright2", N),
        "hdr support": ("display.hdr", S), "touch sampling rate": ("display.touch_sampling_hz", N),
        "screen protection": ("display.protection", S),
        "screen-to-body ratio": ("display.screen_to_body", N),
        "display features": ("display.features", S),
    },
    "design": {
        "height": ("design.height_mm", N), "width": ("design.width_mm", N),
        "thickness": ("design.thickness_mm", N), "weight": ("design.weight_g", N),
        "waterproof": ("design.waterproof", S), "advanced cooling": ("design.cooling", S),
        "rear material": ("design.rear_material", S), "frame material": ("design.frame_material", S),
        "colors": ("_colors", S), "fingerprint scanner": ("design.fingerprint", S),
    },
    "performance": {
        "chipset": ("hardware.chipset", S), "max clock": ("hardware.max_clock_mhz", N),
        "max. clock": ("hardware.max_clock_mhz", N),
        "cpu cores": ("hardware.cpu_cores", S), "architecture": ("hardware.architecture", S),
        "l3 cache": ("hardware.l3_cache", S), "manufacturing": ("hardware.manufacturing", S),
        "lithography process": ("hardware.lithography_nm", N),
        "neural processor (npu)": ("hardware.npu", S),
        "graphics": ("hardware.gpu.graphics", S), "gpu shading units": ("hardware.gpu.shading_units", N),
        "gpu clock": ("hardware.gpu.gpu_clock_mhz", M), "flops": ("hardware.gpu.flops", S),
    },
    "benchmarks": {
        "compute score (gpu)": ("benchmarks.gb6_gpu", N),
        "single-core score": ("benchmarks.gb6_single", N),
        "multi-core score": ("benchmarks.gb6_multi", N),
        "cpu": ("benchmarks.antutu_cpu", N), "gpu": ("benchmarks.antutu_gpu", N),
        "memory": ("benchmarks.antutu_memory", N), "ux": ("benchmarks.antutu_ux", N),
        "total score": ("benchmarks.antutu_total", N),
    },
    "memory": {
        "ram size": ("_ram", S), "memory type": ("memory.memory_type", S),
        "memory clock": ("memory.memory_clock_mhz", N), "channels": ("memory.channels", N),
        "storage size": ("memory.storage_size", F), "storage type": ("memory.storage_type", S),
        "memory card": ("memory.memory_card", S),
    },
    "software": {
        "operating system": ("software.os", S), "rom": ("software.rom", S),
        "os size": ("software.os_size", S), "os updates": ("software.os_updates", S),
        "security updates": ("software.security_updates", S),
    },
    "battery": {
        "capacity": ("battery.capacity_mah", N), "max charge power": ("battery.max_charge_w", N),
        "charge power": ("battery.max_charge_w", N),
        "battery type": ("battery.battery_type", S), "replaceable": ("battery.replaceable", S),
        "wireless charging": ("battery.wireless_charging", S),
        "reverse charging": ("battery.reverse_charging", S),
        "bypass charging": ("battery.bypass_charging", S),
        "fast charging": ("battery.fast_charging", S),
        "full charging time": ("battery.full_charge_time", S),
        "web browsing": ("battery.web", S), "watching video": ("battery.video", S),
        "gaming": ("battery.gaming", S), "standby": ("battery.standby", S),
    },
    "main": {  # top-level camera rows (lens rows handled separately)
        "matrix": ("camera.matrix_mp", N), "image resolution": ("camera.image_resolution", S),
        "zoom": ("camera.zoom", S), "flash": ("camera.flash", S),
        "stabilization": ("camera.stabilization", S),
        "8k video recording": ("camera.video_8k", S), "4k video recording": ("camera.video_4k", S),
        "1080p video recording": ("camera.video_1080p", S), "slow motion": ("camera.slow_motion", S),
        "angle of widest lens": ("camera.widest_angle", S), "lenses": ("camera.lenses", L),
        "camera features": ("camera.features", S),
    },
    "selfie": {
        "megapixels": ("camera.selfie.megapixels", S), "image resolution": ("camera.selfie.image_resolution", S),
        "aperture": ("camera.selfie.aperture", S), "focal length": ("camera.selfie.focal_length", S),
        "sensor": ("camera.selfie.sensor", S), "sensor size": ("camera.selfie.sensor_size", S),
        "pixel size": ("camera.selfie.pixel_size", S), "autofocus": ("camera.selfie.autofocus", S),
        "stabilization": ("camera.selfie.stabilization", S),
        "video resolution": ("camera.selfie.video_resolution", S),
        "depth sensor (tof 3d)": ("camera.selfie.depth_sensor", S),
    },
    "dxo": {
        "bokeh": ("benchmarks.dxo_bokeh", N), "preview": ("benchmarks.dxo_preview", N),
        "zoom": ("benchmarks.dxo_zoom", N),
    },
    "net": {
        "wi-fi standard": ("network.wifi_standard", S), "wi-fi features": ("network.wifi_features", S),
        "bluetooth version": ("network.bluetooth_version", S),
        "bluetooth features": ("network.bluetooth_features", S),
        "usb type": ("network.usb_type", S), "usb version": ("network.usb_version", S),
        "usb features": ("network.usb_features", S), "displayport": ("network.displayport", S),
        "gps": ("network.gps", S), "nfc": ("network.nfc", S), "infrared port": ("network.infrared", S),
        "number of sim": ("network.sim_count", N), "type of sim card": ("network.sim_type", S),
        "esim support": ("network.esim", S), "hybrid slot": ("network.hybrid_slot", S),
        "lte cat": ("network.lte_cat", S), "5g support": ("network.five_g", S),
    },
    "sound": {
        "speakers": ("sound.speakers", S), "headphone audio jack": ("sound.headphone_jack", S),
        "fm radio": ("sound.fm_radio", S), "dolby atmos": ("sound.dolby_atmos", S),
    },
    "other": {
        "release date": ("_release", S), "announced": ("_announced", S),
        "launch price (msrp)": ("other.launch_price", S),
        "sensors": ("other.sensors", S),
    },
}

LENS_FIELDS = {
    "image resolution": "image_resolution", "aperture": "aperture", "focal length": "focal_length",
    "sensor": "sensor", "sensor size": "sensor_size", "pixel size": "pixel_size",
    "autofocus": "autofocus", "stabilization": "stabilization",
}
LENS_ORDER = ["standard", "telephoto", "ultrawide"]

SECTION_ALIASES = {
    "display": "display", "design and build": "design", "performance": "performance",
    "benchmarks": "benchmarks", "memory": "memory", "software": "software", "battery": "battery",
    "main camera": "main", "selfie camera": "selfie", "camera": "main", "dxomark main camera tests": "dxo",
    "connectivity": "net", "sound": "sound", "other": "other",
}

# values that are drawn as charts (not table rows): found by scanning the page text
TEXT_FALLBACKS = [
    ("battery.general", "General battery life", r"^\d{1,2}:\d{2}\s*hr$"),
    ("sound.max_loudness", "Max loudness", r"^\d+(?:\.\d+)?\s*dB"),
    ("benchmarks.dxo_generic", "Generic main camera score", r"^\d{2,3}$"),
    ("benchmarks.dxo_photo", "Photo quality", r"^\d{2,3}$"),
    ("benchmarks.dxo_video", "Video quality", r"^\d{2,3}$"),
]

BRAND_NAMES = {
    "oneplus": "OnePlus", "oppo": "OPPO", "poco": "POCO", "htc": "HTC", "lg": "LG", "zte": "ZTE",
    "hmd": "HMD", "tcl": "TCL", "asus": "ASUS", "vivo": "vivo", "iqoo": "iQOO", "bq": "BQ",
}
TOKEN_FIX = {"iphone": "iPhone", "ipad": "iPad", "fe": "FE", "gt": "GT", "xl": "XL", "se": "SE",
             "ai": "AI", "tecno": "Tecno", "oneplus": "OnePlus", "poco": "POCO"}


# ---------------------------------------------------------------- fetching
def fetch(url, cache_dir: Path, delay: float, retries: int = 4) -> str:
    cache_dir.mkdir(parents=True, exist_ok=True)
    cf = cache_dir / (hashlib.md5(url.encode()).hexdigest() + ".html")
    if cf.exists():
        return cf.read_text(encoding="utf-8")
    err = None
    for attempt in range(1, retries + 1):
        try:
            r = http.get(url, headers=HEADERS, timeout=30, **IMPERSONATE)
            if r.status_code == 200 and len(r.text) > 5000:
                cf.write_text(r.text, encoding="utf-8")
                time.sleep(delay)
                return r.text
            err = f"HTTP {r.status_code}"
        except Exception as e:  # noqa: BLE001
            err = str(e)
        time.sleep(delay * attempt * 2)
    raise RuntimeError(f"Failed to fetch {url}: {err}")


IMAGE_BASE = "https://nanoreview.net/common/images/phone/"


def image_url_for(nr_slug: str) -> str:
    """NanoReview's product photo for a phone (same file used as og:image)."""
    return f"{IMAGE_BASE}{nr_slug}-mini@2x.jpeg"


def download_image(url: str, dest: Path, delay: float, retries: int = 6) -> bool:
    """Download a product photo to dest. Returns True when a usable file exists."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 1000:
        return True
    err = None
    for attempt in range(1, retries + 1):
        try:
            r = http.get(url, headers=HEADERS, timeout=30, **IMPERSONATE)
            if r.status_code == 200 and len(r.content) > 1000:
                dest.write_bytes(r.content)
                time.sleep(delay)
                return True
            err = f"HTTP {r.status_code} ({len(r.content)} bytes)"
        except Exception as e:  # noqa: BLE001
            err = str(e)
        time.sleep(max(delay, 2.0) * attempt * 2)
    print(f"[!] image {url}: {err}", file=sys.stderr)
    return False


# ---------------------------------------------------------------- identity
def slugs_from_url(url):
    path = urlparse(url).path.rstrip("/")
    last = path.split("/")[-1]
    if "/phone-compare/" in path:
        return last.split("-vs-")
    if "/phone/" in path:
        return [last]
    raise ValueError(f"Unsupported URL (need /phone/ or /phone-compare/): {url}")


def pretty_tokens(tokens):
    out = []
    for t in tokens:
        if t in TOKEN_FIX:
            out.append(TOKEN_FIX[t])
        elif re.fullmatch(r"[a-z]+\d+[a-z]*", t):
            prefix = re.match(r"[a-z]+", t).group(0)
            out.append(t.upper() if len(prefix) <= 2 else t.capitalize())
        elif re.fullmatch(r"\d+[a-z]+", t):
            out.append(t.upper())
        else:
            out.append(t.capitalize())
    return " ".join(out)


def identity(nr_slug):
    toks = nr_slug.split("-")
    brand_tok, rest = toks[0], toks[1:]
    brand = BRAND_NAMES.get(brand_tok, brand_tok.capitalize())
    return {
        "slug": "-".join(rest) or nr_slug,
        "name": f"{brand} {pretty_tokens(rest)}".strip(),
        "brand": brand,
        "brand_slug": brand_tok,
        "category": "phone",
    }


def derive_chip(chipset_raw):
    if not chipset_raw:
        return None
    c = re.sub(r"\(.*?\)", "", chipset_raw)
    c = re.sub(r"\b(Mobile Platform|for Galaxy)\b", "", c)
    c = re.sub(r"^(Qualcomm|MediaTek|Samsung|Apple|Google|HiSilicon|Unisoc|Huawei)\s+", "", clean(c))
    return clean(c) or None


def parse_month_year(s):
    for fmt in ("%B %Y", "%b %Y"):
        try:
            return datetime.strptime(clean(s), fmt)
        except ValueError:
            pass
    return None


# ---------------------------------------------------------------- parsing
def cell_value(td):
    for br in td.find_all("br"):
        br.replace_with("\n")
    for li in td.find_all("li"):
        li.insert_before("\n")
    lines = [clean(re.sub(r"^[\-•\u2022]\s*", "", clean(ln))) for ln in td.get_text().split("\n")]
    lines = [ln for ln in lines if ln]
    if not lines:
        return None
    if len(lines) == 1:
        return None if lines[0] in {"-", "–", "—"} else lines[0]
    return lines


def extract_rows(soup, n):
    """Document-order walk. Returns rows: {sec, sub, label, values[n]}"""
    rows, sec, sub = [], None, ""
    for el in soup.find_all(["h2", "h3", "h4", "caption", "tr"]):
        if el.name in ("h2", "h3", "h4", "caption"):
            t = clean(el.get_text())
            alias = SECTION_ALIASES.get(t.lower())
            if alias:
                sec, sub = alias, ""
            elif el.name == "h2":
                sec, sub = None, ""
            elif t:
                sub = t
            continue
        cells = el.find_all(["td", "th"], recursive=False)
        if not cells:
            continue
        label = clean(cells[0].get_text())
        if not label:
            continue
        raw_rest = [clean(c.get_text()) for c in cells[1:]]
        if not any(raw_rest):  # label-only row = (sub)section header
            alias = SECTION_ALIASES.get(label.lower())
            if alias:
                sec, sub = alias, ""
            else:
                sub = label
            continue
        if sec is None:
            continue
        vals = [cell_value(c) for c in cells[1:]]
        if len(vals) == n:
            pass
        elif n == 1:
            vals = vals[:1]
        else:
            vals = (vals + [None] * n)[:n]
        rows.append({"sec": sec, "sub": sub, "label": label.replace("*", "").strip(), "values": vals})
    return rows


def lens_from_sub(sub):
    s = sub.lower()
    if "standard" in s:
        return "standard"
    if "tele" in s:
        return "telephoto"
    if "ultra" in s:
        return "ultrawide"
    return None


def map_phone(idx, rows, lines, intro_text):
    out = {}

    def put(k, v):
        if v is not None and v != "" and k not in out:
            out[k] = v

    compact = any(r["sec"] == "main" and r["label"].lower() in COMPACT_LENS for r in rows)
    counts = Counter()
    for r in rows:
        sec, label, v = r["sec"], r["label"].lower(), r["values"][idx]
        if v is None:
            counts[(sec, label)] += 1
            continue
        c = counts[(sec, label)]
        counts[(sec, label)] += 1

        if sec == "main":
            if label in COMPACT_LENS:  # single-phone page layout
                for k2, val in parse_compact_lens(v).items():
                    put(f"camera.{COMPACT_LENS[label]}.{k2}", val)
                continue
            lens = lens_from_sub(r["sub"])
            if lens is None and compact and label in RULES["selfie"] and label not in RULES["main"]:
                key, fn = RULES["selfie"][label]  # selfie rows share the "Camera" section here
                put(key, fn(v))
                continue
            if lens is None:  # headers not seen as rows -> fall back to occurrence order
                if label in RULES["main"]:
                    if c == 0:
                        key, fn = RULES["main"][label]
                        put(key, fn(v))
                        continue
                    lens = LENS_ORDER[c - 1] if c - 1 < 3 else None
                elif label in LENS_FIELDS:
                    lens = LENS_ORDER[c] if c < 3 else None
            if lens and label in LENS_FIELDS:
                put(f"camera.{lens}.{LENS_FIELDS[label]}", join(v))
                continue
            if label in RULES["main"]:
                key, fn = RULES["main"][label]
                put(key, fn(v))
            continue

        rule = RULES.get(sec, {}).get(label)
        if rule:
            put(rule[0], rule[1](v))

    # temp keys -> final keys
    # روشنایی: مقدار HDR (Max rated brightness in HDR) مرجع است؛ در نبود آن، rated
    bright_hdr = out.pop("_bright2", None)
    bright_rated = out.pop("_bright1", None)
    if bright_hdr is not None or bright_rated is not None:
        out["display.brightness_nits"] = bright_hdr if bright_hdr is not None else bright_rated
    if "_colors" in out:
        out["design.colors"] = out["other.colors"] = out.pop("_colors")
    ram, storage = out.pop("_ram", None), out.get("memory.storage_size")
    if ram and storage:
        ram_gb = max(int(x) for x in re.findall(r"\d+", str(ram))) if re.search(r"\d", str(ram)) else None
        if ram_gb:
            out["variant"] = "ram={}GB storage={} region=global".format(
                ram_gb, re.sub(r"\s+", "", str(storage)))
    announced = out.pop("_announced", None)
    rel = out.pop("_release", None) or announced
    if rel:
        dt = parse_month_year(rel)
        date = dt.strftime("%Y-%m-01") if dt else rel
        # exact day sometimes appears in the intro text ("released on January 17, 2024")
        m = re.search(r"released on ([A-Z][a-z]+ \d{1,2}, \d{4})", intro_text)
        if m and dt and (idx == 0):
            try:
                ex = datetime.strptime(m.group(1), "%B %d, %Y")
                if (ex.year, ex.month) == (dt.year, dt.month):
                    date = ex.strftime("%Y-%m-%d")
            except ValueError:
                pass
        out["release_date"] = out["other.release_date"] = date

    # chart-only values
    n = len(rows[0]["values"]) if rows else 1
    for key, label, pat in TEXT_FALLBACKS:
        if key in out:
            continue
        for i, ln in enumerate(lines):
            if ln.lower() == label.lower():
                vals = lines[i + 1:i + 1 + n]
                if len(vals) == n and all(re.match(pat, x) for x in vals):
                    out[key] = to_num(vals[idx]) if key.startswith("benchmarks.") else vals[idx]
                    break
    return out


SCORE_LABELS = {
    "display": "scores.display",
    "camera": "scores.camera",
    "performance": "scores.performance",
    "gaming": "scores.gaming",
    "battery": "scores.battery",
    "connectivity": "scores.connectivity",
    "nanoreview score": "scores.overall",
}


def extract_scores(soup):
    """NanoReview's /100 bars (Display, Camera, ..., NanoReview Score)."""
    found = []
    for bar in soup.select(".score-bar"):
        name = bar.select_one(".score-bar-name")
        value = bar.select_one(".score-bar-result-square, .score-bar-result-square-dark")
        if name is None or value is None:
            continue
        key = SCORE_LABELS.get(clean(name.get_text()).lower())
        match = re.search(r"\d+", value.get_text())
        if key and match:
            found.append((key, int(match.group(0))))
    return found


def extract_dxo_front(soup):
    """DxOMark front/selfie camera block: overall bar + Photo/Video table."""
    out = {}
    for bar in soup.select(".score-bar"):
        name_el = bar.select_one(".score-bar-name")
        if name_el is None:
            continue
        name = clean(name_el.get_text()).lower()
        if "dxomark" not in name or ("front" not in name and "selfie" not in name):
            continue
        value_el = bar.select_one(".score-bar-result-number, .score-bar-result-square")
        match = re.search(r"\d+", value_el.get_text()) if value_el else None
        if match:
            out["benchmarks.dxo_selfie"] = int(match.group(0))
        card = bar.find_parent("div", class_="card")
        if card is None:
            continue
        for row in card.select("table.specs-table tr"):
            cells = row.find_all("td")
            if len(cells) < 2:
                continue
            label = clean(cells[0].get_text()).lower()
            digits = re.search(r"\d+", clean(cells[1].get_text()))
            if not digits:
                continue
            if label == "photo":
                out["benchmarks.dxo_selfie_photo"] = int(digits.group(0))
            elif label == "video":
                out["benchmarks.dxo_selfie_video"] = int(digits.group(0))
    return out


def memory_configs(soup):
    """<select> options like '8 / 256 GB' -> one list of (ram_gb, storage_gb) per select (per phone)"""
    res = []
    for sel in soup.find_all("select"):
        opts = []
        for o in sel.find_all("option"):
            m = re.fullmatch(r"\s*(\d+)\s*/\s*(\d+)\s*GB\s*", o.get_text())
            if m:
                opts.append((int(m.group(1)), int(m.group(2))))
        if opts:
            res.append(opts)
    return res


def fmt_storage(gb):
    return f"{gb // 1024}TB" if gb >= 1024 and gb % 1024 == 0 else f"{gb}GB"


def scrape_page(html, nr_slugs):
    soup = BeautifulSoup(html, "lxml")
    for t in soup(["script", "style", "noscript"]):
        t.decompose()
    n = len(nr_slugs)
    configs = memory_configs(soup)
    rows = extract_rows(soup, n)
    lines = [clean(x) for x in soup.get_text("\n").split("\n") if clean(x)]
    intro = clean(soup.get_text(" "))[:3000]
    score_items = extract_scores(soup)
    dxo_front = extract_dxo_front(soup)
    score_chunks = [{} for _ in range(n)]
    if n == 1:
        score_chunks[0] = dict(score_items)
    elif len(score_items) == n * len(SCORE_LABELS):
        size = len(SCORE_LABELS)
        for i in range(n):
            score_chunks[i] = dict(score_items[i * size:(i + 1) * size])
    phones = []
    for i, nr_slug in enumerate(nr_slugs):
        rec = identity(nr_slug)
        data = map_phone(i, rows, lines, intro)
        if i < len(configs):
            opts = configs[i]
            data["memory.ram_options"] = ", ".join(f"{fmt_storage(s)} {r}GB RAM" for r, s in opts)
            best_ram = max(r for r, _ in opts)
            data["variant"] = "ram={}GB storage={} region=global".format(
                best_ram, fmt_storage(min(s for r, s in opts if r == best_ram)))
        chip = derive_chip(data.get("hardware.chipset"))
        if chip:
            rec["chip"], rec["chip_slug"] = chip, slugify(chip)
        rec.update(data)
        if i == 0:
            rec.update(dxo_front)
        rec.update(score_chunks[i])
        rec["status"], rec["data_status"] = "available", "scraped"
        raw = [{"section": r["sec"], "sub": r["sub"], "label": r["label"], "value": r["values"][i]}
               for r in rows]
        phones.append((nr_slug, rec, raw))
    return phones


# ---------------------------------------------------------------- output
def finish(rec):
    scrapeable = [k for k in SCHEMA_KEYS if k not in MANAGED]
    filled = sum(1 for k in scrapeable if rec.get(k) not in (None, ""))
    rec["completeness"] = round(filled / len(scrapeable), 2)
    return {k: rec[k] for k in SCHEMA_KEYS if k in rec and rec[k] not in (None, "")} | {
        k: v for k, v in rec.items() if k not in SCHEMA_KEYS and v not in (None, "")}


def write_csv(path, rec):
    with open(path, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh, quoting=csv.QUOTE_ALL, lineterminator="\r\n")
        w.writerow(["field", "value"])
        for k, v in rec.items():
            w.writerow([k, v])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs", nargs="+", help="URLs or a .txt file with one URL per line")
    ap.add_argument("--out", default="data")
    ap.add_argument("--delay", type=float, default=3.0)
    ap.add_argument("--skip-images", action="store_true",
                    help="do not download product photos")
    args = ap.parse_args()

    urls = []
    for i in args.inputs:
        if i.startswith("http"):
            urls.append(i)
        elif not Path(i).exists() and re.fullmatch(r"[a-z0-9\-]+", i):
            urls.append(f"https://nanoreview.net/en/phone/{i}")  # plain slug
        else:
            urls += [x.strip() for x in Path(i).read_text(encoding="utf-8").splitlines()
                     if x.strip().startswith("http")]

    out = Path(args.out)
    (out / "raw").mkdir(parents=True, exist_ok=True)
    db, report = {}, []
    for url in urls:
        try:
            html = fetch(url, out / "cache", args.delay)
            phones = scrape_page(html, slugs_from_url(url))
        except Exception as e:  # noqa: BLE001
            print(f"[!] {url}: {e}", file=sys.stderr)
            continue
        for nr_slug, rec, raw in phones:
            if nr_slug in db:  # same phone from another page: fill gaps only
                for k, v in rec.items():
                    db[nr_slug].setdefault(k, v)
            else:
                db[nr_slug] = rec
            (out / "raw" / f"{nr_slug}.json").write_text(
                json.dumps(raw, ensure_ascii=False, indent=1), encoding="utf-8")

    final = []
    for nr_slug, rec in db.items():
        if not args.skip_images:
            dest = out / "images" / f"{nr_slug}.jpg"
            if download_image(image_url_for(nr_slug), dest, args.delay):
                rec["image_url"] = f"/phones/{nr_slug}.jpg"
            else:
                print(f"[!] {nr_slug}: photo not downloaded", file=sys.stderr)
        rec = finish(rec)
        write_csv(out / f"{nr_slug}.csv", rec)
        final.append(rec)
        missing = [k for k in SCHEMA_KEYS if k not in rec and k not in MANAGED | {"id"}]
        report.append(f"{rec['name']}: completeness {rec['completeness']} | missing {len(missing)}\n  "
                      + ", ".join(missing))
        print(f"[+] {rec['name']}: {len(rec)} fields, completeness {rec['completeness']}")

    (out / "phones.json").write_text(json.dumps(final, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "report.txt").write_text("\n\n".join(report), encoding="utf-8")
    print(f"Done -> {out}  (see report.txt for fields that were not found)")


if __name__ == "__main__":
    main()
