"""Sample data: 24 phones released in 2019 or later, plus chips, sources and tests.

Benchmark numbers are samples so the schema and API can be exercised; real data
must come from an authorized source or an in-house test (docs sections 2 and 19).
"""

import asyncio
from datetime import date

from sqlalchemy import select

from app.core.config import get_settings
from app.db.session import SessionLocal
from app.modules.auth.models import AdminUser
from app.modules.auth.security import hash_password
from app.modules.benchmarks.models import (
    BenchmarkResult,
    BenchmarkSource,
    BenchmarkTest,
)
from app.modules.catalog.models import (
    Brand,
    Category,
    Product,
    ProductExternalId,
    ProductFieldValue,
    ProductVariant,
)
from app.modules.catalog.service import canonical_key, compute_completeness
from app.modules.chips.models import Chip
from app.modules.compare.service import recompute_category_scores

PHONE_SPEC_SCHEMA = {
    "type": "object",
    "required": [
        "display.size_in",
        "display.refresh_hz",
        "battery.capacity_mah",
        "battery.charging_w",
        "memory.ram_gb",
        "memory.storage_gb",
        "camera.main_mp",
        "body.weight_g",
        "platform.os",
    ],
    "properties": {
        "display": {
            "type": "object",
            "properties": {
                "size_in": {"type": "number"},
                "refresh_hz": {"type": "integer"},
                "type": {"type": "string"},
            },
        },
        "battery": {
            "type": "object",
            "properties": {
                "capacity_mah": {"type": "integer"},
                "charging_w": {"type": "integer"},
            },
        },
        "memory": {
            "type": "object",
            "properties": {
                "ram_gb": {"type": "integer"},
                "storage_gb": {"type": "integer"},
            },
        },
        "camera": {
            "type": "object",
            "properties": {
                "main_mp": {"type": "number"},
                "ultrawide_mp": {"type": "number"},
                "telephoto_mp": {"type": "number"},
            },
        },
        "body": {"type": "object", "properties": {"weight_g": {"type": "number"}}},
        "platform": {"type": "object", "properties": {"os": {"type": "string"}}},
    },
}

CATEGORIES = [
    ("phone", "گوشی هوشمند", "Smartphone", PHONE_SPEC_SCHEMA),
    (
        "desktop_cpu",
        "پردازنده دسکتاپ",
        "Desktop CPU",
        {
            "type": "object",
            "required": ["cores", "threads", "tdp_w"],
            "properties": {
                "cores": {"type": "integer"},
                "threads": {"type": "integer"},
                "tdp_w": {"type": "integer"},
            },
        },
    ),
    (
        "desktop_gpu",
        "کارت گرافیک دسکتاپ",
        "Desktop GPU",
        {
            "type": "object",
            "required": ["vram_gb", "tdp_w"],
            "properties": {"vram_gb": {"type": "integer"}, "tdp_w": {"type": "integer"}},
        },
    ),
]

BRANDS = [
    ("samsung", "Samsung"),
    ("apple", "Apple"),
    ("xiaomi", "Xiaomi"),
    ("redmi", "Redmi"),
    ("poco", "POCO"),
    ("google", "Google"),
    ("oneplus", "OnePlus"),
    ("oppo", "OPPO"),
    ("vivo", "vivo"),
    ("realme", "realme"),
    ("honor", "Honor"),
    ("huawei", "Huawei"),
    ("motorola", "Motorola"),
    ("nothing", "Nothing"),
    ("sony", "Sony"),
    ("asus", "ASUS"),
    ("infinix", "Infinix"),
    ("tecno", "Tecno"),
    ("qualcomm", "Qualcomm"),
    ("mediatek", "MediaTek"),
    ("intel", "Intel"),
    ("nvidia", "NVIDIA"),
]

CHIPS = [
    ("snapdragon-8-gen-3", "Snapdragon 8 Gen 3", "qualcomm", "mobile_soc", {"process_nm": 4, "cores": 8, "gpu": "Adreno 750"}),
    ("snapdragon-8-gen-2", "Snapdragon 8 Gen 2", "qualcomm", "mobile_soc", {"process_nm": 4, "cores": 8, "gpu": "Adreno 740"}),
    ("snapdragon-8-plus-gen-1", "Snapdragon 8+ Gen 1", "qualcomm", "mobile_soc", {"process_nm": 4, "cores": 8, "gpu": "Adreno 730"}),
    ("snapdragon-7s-gen-2", "Snapdragon 7s Gen 2", "qualcomm", "mobile_soc", {"process_nm": 4, "cores": 8, "gpu": "Adreno 710"}),
    ("snapdragon-7-gen-3", "Snapdragon 7 Gen 3", "qualcomm", "mobile_soc", {"process_nm": 4, "cores": 8, "gpu": "Adreno 720"}),
    ("exynos-1380", "Exynos 1380", "samsung", "mobile_soc", {"process_nm": 5, "cores": 8, "gpu": "Mali-G68 MP5"}),
    ("a17-pro", "Apple A17 Pro", "apple", "mobile_soc", {"process_nm": 3, "cores": 6, "gpu": "Apple GPU 6-core"}),
    ("a16-bionic", "Apple A16 Bionic", "apple", "mobile_soc", {"process_nm": 4, "cores": 6, "gpu": "Apple GPU 5-core"}),
    ("a15-bionic", "Apple A15 Bionic", "apple", "mobile_soc", {"process_nm": 5, "cores": 6, "gpu": "Apple GPU 5-core"}),
    ("tensor-g3", "Google Tensor G3", "google", "mobile_soc", {"process_nm": 4, "cores": 9, "gpu": "Mali-G715"}),
    ("tensor-g2", "Google Tensor G2", "google", "mobile_soc", {"process_nm": 5, "cores": 8, "gpu": "Mali-G710"}),
    ("dimensity-8300-ultra", "Dimensity 8300 Ultra", "mediatek", "mobile_soc", {"process_nm": 4, "cores": 8, "gpu": "Mali-G615"}),
    ("dimensity-9000", "Dimensity 9000", "mediatek", "mobile_soc", {"process_nm": 4, "cores": 8, "gpu": "Mali-G710"}),
    ("dimensity-9300", "Dimensity 9300", "mediatek", "mobile_soc", {"process_nm": 4, "cores": 8, "gpu": "Immortalis-G720"}),
    ("dimensity-8020", "Dimensity 8020", "mediatek", "mobile_soc", {"process_nm": 6, "cores": 8, "gpu": "Mali-G77"}),
    ("helio-g99", "Helio G99", "mediatek", "mobile_soc", {"process_nm": 6, "cores": 8, "gpu": "Mali-G57"}),
    ("intel-core-i9-14900k", "Core i9-14900K", "intel", "desktop_cpu", {"cores": 24, "threads": 32, "tdp_w": 253}),
    ("nvidia-rtx-4080", "GeForce RTX 4080", "nvidia", "desktop_gpu", {"vram_gb": 16, "tdp_w": 320}),
]

SOURCES = [
    ("geekbench", "Geekbench", "benchmark", "نتایج عمومی Geekbench Browser؛ شرایط استفاده منبع رعایت شود.", "https://browser.geekbench.com"),
    ("antutu", "AnTuTu", "benchmark", "استفاده تجاری نیازمند هماهنگی با AnTuTu است.", "https://www.antutu.com"),
    ("dxomark", "DXOMark", "benchmark", "امتیازها دارایی DXOMark است؛ نمایش با ذکر منبع.", "https://www.dxomark.com"),
    ("mobocal", "Mobocal Lab", "in-house", "تست اختصاصی موبوکال (مالکیت خودمان).", None),
    ("gsmarena", "GSMArena", "specs", "فقط برای تطبیق شناسه؛ هات‌لینک تصویر ممنوع.", "https://www.gsmarena.com"),
]

TESTS = [
    ("geekbench6-single", "geekbench", "Geekbench 6 Single-Core", "pts", True, "product", "performance"),
    ("geekbench6-multi", "geekbench", "Geekbench 6 Multi-Core", "pts", True, "product", "performance"),
    ("antutu-v10-total", "antutu", "AnTuTu v10 Total", "pts", True, "product", "performance"),
    ("antutu-v10-cpu", "antutu", "AnTuTu v10 CPU", "pts", True, "product", "performance"),
    ("antutu-v10-gpu", "antutu", "AnTuTu v10 GPU", "pts", True, "product", "performance"),
    ("antutu-v10-mem", "antutu", "AnTuTu v10 Memory", "pts", True, "product", "performance"),
    ("antutu-v10-ux", "antutu", "AnTuTu v10 UX", "pts", True, "product", "performance"),
    ("dxomark-camera-total", "dxomark", "DXOMark Camera", "pts", True, "product", "camera"),
    ("mobocal-battery-hours", "mobocal", "Mobocal Battery Endurance", "h", True, "product", "battery"),
]

# brand, name, slug, year, month, chip, ram, storage, battery, charge_w,
# display_in, refresh, weight_g, os, antutu, gb6_single, gb6_multi, dxo_camera, battery_hours
DEVICES = [
    ("samsung", "Galaxy S24 Ultra", "galaxy-s24-ultra", 2024, 1, "snapdragon-8-gen-3", 12, 256, 5000, 45, 6.8, 120, 232, "Android 14", 2050000, 2250, 6900, 144, 15.4),
    ("samsung", "Galaxy S23", "galaxy-s23", 2023, 2, "snapdragon-8-gen-2", 8, 128, 3900, 25, 6.1, 120, 168, "Android 13", 1520000, 1950, 5200, 128, 13.9),
    ("samsung", "Galaxy A54", "galaxy-a54", 2023, 3, "exynos-1380", 8, 128, 5000, 25, 6.4, 120, 202, "Android 13", 590000, 1050, 2900, None, 14.2),
    ("apple", "iPhone 15 Pro Max", "iphone-15-pro-max", 2023, 9, "a17-pro", 8, 256, 4441, 27, 6.7, 120, 221, "iOS 17", 1480000, 2900, 7200, 154, 16.1),
    ("apple", "iPhone 15", "iphone-15", 2023, 9, "a16-bionic", 6, 128, 3349, 20, 6.1, 60, 171, "iOS 17", 1380000, 2450, 6300, 145, 14.8),
    ("apple", "iPhone 13", "iphone-13", 2021, 9, "a15-bionic", 4, 128, 3240, 20, 6.1, 60, 174, "iOS 15", 1130000, 2200, 5400, 137, 14.0),
    ("xiaomi", "Xiaomi 14", "xiaomi-14", 2024, 2, "snapdragon-8-gen-3", 12, 256, 4610, 90, 6.36, 120, 193, "Android 14", 1980000, 2200, 6800, 138, 13.6),
    ("redmi", "Redmi Note 13 Pro", "redmi-note-13-pro", 2024, 1, "snapdragon-7s-gen-2", 8, 256, 5100, 67, 6.67, 120, 187, "Android 13", 570000, 940, 2700, None, 15.0),
    ("poco", "POCO X6 Pro", "poco-x6-pro", 2024, 1, "dimensity-8300-ultra", 12, 256, 5000, 67, 6.67, 120, 186, "Android 14", 1420000, 1450, 4700, None, 14.4),
    ("google", "Pixel 8 Pro", "pixel-8-pro", 2023, 10, "tensor-g3", 12, 128, 5050, 30, 6.7, 120, 213, "Android 14", 1150000, 1750, 4500, 153, 14.9),
    ("google", "Pixel 7a", "pixel-7a", 2023, 5, "tensor-g2", 8, 128, 4385, 18, 6.1, 90, 193, "Android 13", 810000, 1450, 3600, 133, 13.2),
    ("oneplus", "OnePlus 12", "oneplus-12", 2024, 1, "snapdragon-8-gen-3", 12, 256, 5400, 100, 6.82, 120, 220, "Android 14", 2090000, 2260, 7000, 145, 15.9),
    ("oneplus", "OnePlus Nord 3", "oneplus-nord-3", 2023, 7, "dimensity-9000", 8, 128, 5000, 80, 6.74, 120, 193, "Android 13", 1180000, 1600, 4300, None, 14.1),
    ("oppo", "Find X7 Ultra", "find-x7-ultra", 2024, 1, "snapdragon-8-gen-3", 12, 256, 5000, 100, 6.82, 120, 221, "Android 14", 2040000, 2230, 6900, 157, 14.6),
    ("vivo", "X100 Pro", "x100-pro", 2024, 1, "dimensity-9300", 12, 256, 5400, 100, 6.78, 120, 221, "Android 14", 2130000, 2280, 7300, 150, 15.2),
    ("realme", "GT 5 Pro", "gt-5-pro", 2023, 12, "snapdragon-8-gen-3", 12, 256, 5400, 100, 6.78, 144, 218, "Android 14", 2070000, 2240, 6950, None, 14.8),
    ("honor", "Magic6 Pro", "magic6-pro", 2024, 1, "snapdragon-8-gen-3", 12, 256, 5600, 80, 6.8, 120, 225, "Android 14", 2010000, 2210, 6800, 152, 16.3),
    ("huawei", "P60 Pro", "p60-pro", 2023, 3, "snapdragon-8-plus-gen-1", 8, 256, 4815, 88, 6.67, 120, 200, "HarmonyOS 3.1", 1050000, 1700, 4600, 156, 13.1),
    ("motorola", "Edge 50 Pro", "edge-50-pro", 2024, 4, "snapdragon-7-gen-3", 12, 256, 4500, 125, 6.7, 144, 186, "Android 14", 720000, 1150, 3200, None, 13.8),
    ("nothing", "Phone (2)", "phone-2", 2023, 7, "snapdragon-8-plus-gen-1", 12, 256, 4700, 45, 6.7, 120, 201, "Android 13", 1250000, 1750, 4700, None, 14.3),
    ("sony", "Xperia 1 V", "xperia-1-v", 2023, 6, "snapdragon-8-gen-2", 12, 256, 5000, 30, 6.5, 120, 187, "Android 13", 1490000, 1980, 5300, 129, 14.7),
    ("asus", "ROG Phone 8", "rog-phone-8", 2024, 1, "snapdragon-8-gen-3", 16, 256, 5500, 65, 6.78, 165, 225, "Android 14", 2110000, 2270, 7100, None, 16.8),
    ("infinix", "Zero 30 5G", "zero-30-5g", 2023, 9, "dimensity-8020", 12, 256, 5000, 68, 6.78, 120, 185, "Android 13", 720000, 1050, 3100, None, 13.5),
    ("tecno", "Camon 20 Pro", "camon-20-pro", 2023, 5, "helio-g99", 8, 256, 5000, 33, 6.67, 120, 190, "Android 13", 420000, 730, 2100, None, 12.9),
]


async def _get_or_create(session, model, lookup: dict, defaults: dict):
    """Idempotent upsert: update the row when it exists, otherwise create it."""
    instance = await session.scalar(select(model).filter_by(**lookup))
    if instance is not None:
        for key, value in defaults.items():
            setattr(instance, key, value)
        return instance, False
    instance = model(**lookup, **defaults)
    session.add(instance)
    await session.flush()
    return instance, True


async def seed() -> dict:
    settings = get_settings()
    stats = {"categories": 0, "brands": 0, "chips": 0, "products": 0, "results": 0, "admin": 0}

    async with SessionLocal() as session:
        categories: dict[str, Category] = {}
        for slug, name_fa, name_en, schema in CATEGORIES:
            category, created = await _get_or_create(
                session,
                Category,
                {"slug": slug},
                {"name_fa": name_fa, "name_en": name_en, "spec_schema": schema},
            )
            if created:
                stats["categories"] += 1
            categories[slug] = category

        brands: dict[str, Brand] = {}
        for slug, name in BRANDS:
            brand, created = await _get_or_create(
                session, Brand, {"slug": slug}, {"name": name}
            )
            if created:
                stats["brands"] += 1
            brands[slug] = brand
        await session.commit()

        chips: dict[str, Chip] = {}
        for slug, name, brand_slug, chip_type, specs in CHIPS:
            chip, created = await _get_or_create(
                session,
                Chip,
                {"slug": slug},
                {
                    "name": name,
                    "type": chip_type,
                    "brand_id": brands[brand_slug].id,
                    "specs": specs,
                },
            )
            if created:
                stats["chips"] += 1
            chips[slug] = chip
        await session.commit()

        sources: dict[str, BenchmarkSource] = {}
        for slug, name, kind, license_note, website in SOURCES:
            source, _ = await _get_or_create(
                session,
                BenchmarkSource,
                {"slug": slug},
                {"name": name, "kind": kind, "license_note": license_note, "website": website},
            )
            sources[slug] = source
        await session.commit()

        tests: dict[str, BenchmarkTest] = {}
        for slug, source_slug, name, unit, higher_is_better, target_type, bucket in TESTS:
            test, _ = await _get_or_create(
                session,
                BenchmarkTest,
                {"slug": slug},
                {
                    "source_id": sources[source_slug].id,
                    "name": name,
                    "unit": unit,
                    "higher_is_better": higher_is_better,
                    "target_type": target_type,
                    "score_bucket": bucket,
                },
            )
            tests[slug] = test
        await session.commit()

        phone_category = categories["phone"]
        gsmarena = sources["gsmarena"]

        for device in DEVICES:
            (
                brand_slug, name, slug, year, month, chip_slug, ram, storage, battery,
                charge_w, display_in, refresh, weight, os_name, antutu, gb6_s, gb6_m,
                dxo, battery_hours,
            ) = device
            key = canonical_key(brand_slug, name)
            existing = await session.scalar(select(Product).where(Product.canonical_key == key))
            if existing is not None:
                continue

            specs = {
                "display": {"size_in": display_in, "refresh_hz": refresh, "type": "AMOLED"},
                "battery": {"capacity_mah": battery, "charging_w": charge_w},
                "memory": {"ram_gb": ram, "storage_gb": storage},
                "camera": {"main_mp": 50, "ultrawide_mp": 12, "telephoto_mp": 10},
                "body": {"weight_g": weight},
                "platform": {"os": os_name, "chip": chips[chip_slug].name},
            }

            brand_name = brands[brand_slug].name
            display_name = (
                name if name.lower().startswith(brand_name.lower()) else f"{brand_name} {name}"
            )
            product = Product(
                category_id=phone_category.id,
                brand_id=brands[brand_slug].id,
                slug=slug,
                name=display_name,
                canonical_key=key,
                release_date=date(year, month, 1),
                status="available",
                data_status="sample",
                specs=specs,
                chip_id=chips[chip_slug].id,
                completeness=compute_completeness(specs, phone_category.spec_schema),
            )
            product.variants.append(
                ProductVariant(ram_gb=ram, storage_gb=storage, region="global")
            )
            session.add(product)
            await session.flush()
            stats["products"] += 1

            session.add(
                ProductExternalId(
                    product_id=product.id,
                    source="gsmarena",
                    external_id=slug,
                    url=f"https://www.gsmarena.com/{slug}-{product.id}.php",
                )
            )
            for field_key, value in (
                ("battery.capacity_mah", battery),
                ("display.size_in", display_in),
                ("memory.ram_gb", ram),
            ):
                session.add(
                    ProductFieldValue(
                        product_id=product.id,
                        field_key=field_key,
                        source_id=gsmarena.id,
                        value=value,
                        confidence=0.6,
                    )
                )

            results = {
                "geekbench6-single": (gb6_s, "6"),
                "geekbench6-multi": (gb6_m, "6"),
                "antutu-v10-total": (antutu, "v10"),
                "antutu-v10-cpu": (int(antutu * 0.30), "v10"),
                "antutu-v10-gpu": (int(antutu * 0.35), "v10"),
                "antutu-v10-mem": (int(antutu * 0.15), "v10"),
                "antutu-v10-ux": (int(antutu * 0.20), "v10"),
                "mobocal-battery-hours": (battery_hours, "1"),
            }
            if dxo is not None:
                results["dxomark-camera-total"] = (dxo, "v2")

            for test_slug, (value, version) in results.items():
                session.add(
                    BenchmarkResult(
                        test_id=tests[test_slug].id,
                        product_id=product.id,
                        value=value,
                        version=version,
                    )
                )
                stats["results"] += 1

        admin = await session.scalar(
            select(AdminUser).where(AdminUser.email == settings.admin_email)
        )
        if admin is None:
            session.add(
                AdminUser(
                    email=settings.admin_email,
                    password_hash=hash_password(settings.admin_password),
                    role="admin",
                )
            )
            stats["admin"] = 1

        await session.commit()
        scored = await recompute_category_scores(session, "phone")
        stats["scored"] = scored

    return stats


if __name__ == "__main__":
    print(asyncio.run(seed()))
