// Specs model modeled after NanoReview.
// Labels are Persian but values and units are rendered in English
// (e.g. "nanometers" and "GHz" stay English while the label is Persian).

export type ValueKind = "text" | "number" | "list" | "mm" | "g" | "bool";
export type Better = "higher" | "lower" | null;

export type SpecField = {
  key: string;
  label: string;
  kind?: ValueKind;
  unit?: string;
  better?: Better;
};

export type SpecSection = {
  title?: string;
  fields: SpecField[];
};

export type SpecGroup = {
  key: string;
  title: string;
  sections: SpecSection[];
};

export const SPEC_GROUPS: SpecGroup[] = [
  {
    key: "display",
    title: "صفحه نمایش",
    sections: [
      {
        fields: [
          { key: "display.type", label: "نوع نمایشگر" },
          { key: "display.size_in", label: "اندازه", kind: "number", unit: "inches" },
          { key: "display.resolution", label: "رزولوشن" },
          { key: "display.aspect_ratio", label: "نسبت تصویر" },
          { key: "display.ppi", label: "تراکم پیکسل", kind: "number", unit: "ppi", better: "higher" },
          { key: "display.refresh_hz", label: "نرخ نوسازی", kind: "number", unit: "Hz", better: "higher" },
          { key: "display.adaptive_refresh", label: "نرخ نوسازی تطبیقی" },
          { key: "display.brightness_nits", label: "حداکثر روشنایی", kind: "number", unit: "nits", better: "higher" },
          { key: "display.hdr", label: "پشتیبانی HDR" },
          { key: "display.touch_sampling_hz", label: "نرخ نمونه‌برداری لمسی", kind: "number", unit: "Hz" },
          { key: "display.protection", label: "محافظ صفحه" },
          { key: "display.screen_to_body", label: "نسبت صفحه به بدنه", kind: "number", unit: "%", better: "higher" },
          { key: "display.features", label: "ویژگی‌های نمایشگر", kind: "list" },
        ],
      },
    ],
  },
  {
    key: "design",
    title: "طراحی",
    sections: [
      {
        fields: [
          { key: "design.height_mm", label: "ارتفاع", kind: "mm" },
          { key: "design.width_mm", label: "عرض", kind: "mm" },
          { key: "design.thickness_mm", label: "ضخامت", kind: "mm", better: "lower" },
          { key: "design.weight_g", label: "وزن", kind: "g", better: "lower" },
          { key: "design.waterproof", label: "ضدآب" },
          { key: "design.cooling", label: "خنک‌کنندهٔ پیشرفته" },
          { key: "design.rear_material", label: "جنس پشت" },
          { key: "design.frame_material", label: "جنس فریم" },
          { key: "design.colors", label: "رنگ‌ها", kind: "list" },
          { key: "design.fingerprint", label: "حسگر اثر انگشت" },
        ],
      },
    ],
  },
  {
    key: "hardware",
    title: "سخت‌افزار و عملکرد",
    sections: [
      {
        title: "پردازنده",
        fields: [
          { key: "hardware.chipset", label: "تراشه" },
          { key: "hardware.max_clock_mhz", label: "حداکثر فرکانس", kind: "number", unit: "MHz", better: "higher" },
          { key: "hardware.cpu_cores", label: "تعداد هسته‌ها" },
          { key: "hardware.architecture", label: "معماری", kind: "list" },
          { key: "hardware.l3_cache", label: "حافظهٔ کش L3" },
          { key: "hardware.manufacturing", label: "سازنده" },
          { key: "hardware.lithography_nm", label: "فرایند ساخت", kind: "number", unit: "nanometers", better: "lower" },
          { key: "hardware.npu", label: "پردازندهٔ عصبی (NPU)" },
        ],
      },
      {
        title: "گرافیک (GPU)",
        fields: [
          { key: "hardware.gpu.graphics", label: "گرافیک" },
          { key: "hardware.gpu.shading_units", label: "واحدهای سایه‌زن", kind: "number" },
          { key: "hardware.gpu.gpu_clock_mhz", label: "فرکانس GPU", kind: "number", unit: "MHz" },
          { key: "hardware.gpu.flops", label: "FLOPS" },
        ],
      },
    ],
  },
  {
    key: "memory",
    title: "حافظه",
    sections: [
      {
        title: "رم",
        fields: [
          { key: "memory.ram_options", label: "گزینه‌های رم" },
          { key: "memory.memory_type", label: "نوع حافظه" },
          { key: "memory.memory_clock_mhz", label: "فرکانس حافظه", kind: "number", unit: "MHz" },
          { key: "memory.channels", label: "تعداد کانال", kind: "number" },
        ],
      },
      {
        title: "حافظهٔ داخلی",
        fields: [
          { key: "memory.storage_size", label: "حجم حافظه" },
          { key: "memory.storage_type", label: "نوع حافظه" },
          { key: "memory.memory_card", label: "کارت حافظه" },
        ],
      },
    ],
  },
  {
    key: "software",
    title: "نرم‌افزار",
    sections: [
      {
        fields: [
          { key: "software.os", label: "سیستم‌عامل" },
          { key: "software.rom", label: "رابط کاربری" },
          { key: "software.os_size", label: "حجم سیستم‌عامل" },
          { key: "software.os_updates", label: "به‌روزرسانی سیستم‌عامل" },
          { key: "software.security_updates", label: "به‌روزرسانی امنیتی" },
        ],
      },
    ],
  },
  {
    key: "battery",
    title: "باتری",
    sections: [
      {
        title: "باتری",
        fields: [
          { key: "battery.capacity_mah", label: "ظرفیت", kind: "number", unit: "mAh", better: "higher" },
          { key: "battery.max_charge_w", label: "حداکثر توان شارژ", kind: "number", unit: "W", better: "higher" },
          { key: "battery.battery_type", label: "نوع باتری" },
          { key: "battery.replaceable", label: "قابل تعویض" },
          { key: "battery.wireless_charging", label: "شارژ بی‌سیم" },
          { key: "battery.reverse_charging", label: "شارژ معکوس" },
          { key: "battery.bypass_charging", label: "شارژ بای‌پس" },
          { key: "battery.fast_charging", label: "شارژ سریع" },
          { key: "battery.full_charge_time", label: "زمان شارژ کامل" },
        ],
      },
      {
        title: "عمر باتری",
        fields: [
          { key: "battery.web", label: "وب‌گردی" },
          { key: "battery.video", label: "تماشای ویدیو" },
          { key: "battery.gaming", label: "بازی" },
          { key: "battery.standby", label: "حالت آماده‌به‌کار" },
          { key: "battery.general", label: "عمر کلی باتری" },
        ],
      },
    ],
  },
  {
    key: "camera",
    title: "دوربین",
    sections: [
      {
        title: "دوربین اصلی",
        fields: [
          { key: "camera.matrix_mp", label: "رزولوشن", kind: "number", unit: "megapixels", better: "higher" },
          { key: "camera.image_resolution", label: "ابعاد تصویر" },
          { key: "camera.zoom", label: "زوم" },
          { key: "camera.flash", label: "فلش" },
          { key: "camera.stabilization", label: "لرزشگیر" },
          { key: "camera.video_8k", label: "ضبط ویدیو 8K" },
          { key: "camera.video_4k", label: "ضبط ویدیو 4K" },
          { key: "camera.video_1080p", label: "ضبط ویدیو 1080p" },
          { key: "camera.slow_motion", label: "حرکت آهسته" },
          { key: "camera.widest_angle", label: "زاویهٔ وسیع‌ترین لنز" },
          { key: "camera.lenses", label: "لنزها", kind: "list" },
          { key: "camera.features", label: "ویژگی‌های دوربین", kind: "list" },
        ],
      },
      {
        title: "لنز استاندارد",
        fields: [
          { key: "camera.standard.image_resolution", label: "رزولوشن تصویر" },
          { key: "camera.standard.aperture", label: "دیافراگم" },
          { key: "camera.standard.focal_length", label: "فاصلهٔ کانونی" },
          { key: "camera.standard.sensor", label: "سنسور" },
          { key: "camera.standard.sensor_size", label: "اندازهٔ سنسور" },
          { key: "camera.standard.pixel_size", label: "اندازهٔ پیکسل" },
          { key: "camera.standard.autofocus", label: "فوکوس خودکار" },
          { key: "camera.standard.stabilization", label: "لرزشگیر" },
        ],
      },
      {
        title: "لنز تله‌فوتو",
        fields: [
          { key: "camera.telephoto.image_resolution", label: "رزولوشن تصویر" },
          { key: "camera.telephoto.aperture", label: "دیافراگم" },
          { key: "camera.telephoto.focal_length", label: "فاصلهٔ کانونی" },
          { key: "camera.telephoto.sensor", label: "سنسور" },
          { key: "camera.telephoto.sensor_size", label: "اندازهٔ سنسور" },
          { key: "camera.telephoto.pixel_size", label: "اندازهٔ پیکسل" },
          { key: "camera.telephoto.stabilization", label: "لرزشگیر" },
        ],
      },
      {
        title: "لنز فوق عریض",
        fields: [
          { key: "camera.ultrawide.image_resolution", label: "رزولوشن تصویر" },
          { key: "camera.ultrawide.aperture", label: "دیافراگم" },
          { key: "camera.ultrawide.focal_length", label: "فاصلهٔ کانونی" },
          { key: "camera.ultrawide.sensor", label: "سنسور" },
          { key: "camera.ultrawide.sensor_size", label: "اندازهٔ سنسور" },
          { key: "camera.ultrawide.pixel_size", label: "اندازهٔ پیکسل" },
          { key: "camera.ultrawide.stabilization", label: "لرزشگیر" },
        ],
      },
      {
        title: "دوربین سلفی",
        fields: [
          { key: "camera.selfie.megapixels", label: "مگاپیکسل" },
          { key: "camera.selfie.image_resolution", label: "ابعاد تصویر" },
          { key: "camera.selfie.aperture", label: "دیافراگم" },
          { key: "camera.selfie.focal_length", label: "فاصلهٔ کانونی" },
          { key: "camera.selfie.sensor", label: "سنسور" },
          { key: "camera.selfie.sensor_size", label: "اندازهٔ سنسور" },
          { key: "camera.selfie.pixel_size", label: "اندازهٔ پیکسل" },
          { key: "camera.selfie.autofocus", label: "فوکوس خودکار" },
          { key: "camera.selfie.stabilization", label: "لرزشگیر" },
          { key: "camera.selfie.video_resolution", label: "رزولوشن ویدیو" },
          { key: "camera.selfie.depth_sensor", label: "سنسور عمق (TOF 3D)" },
        ],
      },
    ],
  },
  {
    key: "network",
    title: "شبکه و اتصالات",
    sections: [
      {
        title: "اتصالات",
        fields: [
          { key: "network.wifi_standard", label: "استاندارد Wi-Fi" },
          { key: "network.wifi_features", label: "ویژگی‌های Wi-Fi", kind: "list" },
          { key: "network.bluetooth_version", label: "نسخهٔ بلوتوث" },
          { key: "network.bluetooth_features", label: "ویژگی‌های بلوتوث" },
          { key: "network.usb_type", label: "نوع USB" },
          { key: "network.usb_version", label: "نسخهٔ USB" },
          { key: "network.usb_features", label: "ویژگی‌های USB", kind: "list" },
          { key: "network.displayport", label: "DisplayPort" },
          { key: "network.gps", label: "GPS" },
          { key: "network.nfc", label: "NFC" },
          { key: "network.infrared", label: "درگاه مادون قرمز" },
          { key: "other.sensors", label: "سنسورها", kind: "list" },
        ],
      },
      {
        title: "شبکه",
        fields: [
          { key: "network.sim_count", label: "تعداد سیم‌کارت" },
          { key: "network.sim_type", label: "نوع سیم‌کارت" },
          { key: "network.esim", label: "پشتیبانی eSIM" },
          { key: "network.hybrid_slot", label: "درگاه هیبریدی" },
          { key: "network.lte_cat", label: "دستهٔ LTE" },
          { key: "network.five_g", label: "پشتیبانی 5G" },
        ],
      },
    ],
  },
  {
    key: "sound",
    title: "صدا",
    sections: [
      {
        fields: [
          { key: "sound.speakers", label: "بلندگو" },
          { key: "sound.headphone_jack", label: "جک هدفون" },
          { key: "sound.fm_radio", label: "رادیو FM" },
          { key: "sound.dolby_atmos", label: "Dolby Atmos" },
          { key: "sound.max_loudness", label: "حداکثر بلندی صدا" },
        ],
      },
    ],
  },
  {
    key: "other",
    title: "سایر مشخصات",
    sections: [
      {
        fields: [
          { key: "other.release_date", label: "تاریخ عرضه" },
          { key: "other.launch_price", label: "قیمت عرضه" },
          { key: "other.colors", label: "رنگ‌ها", kind: "list" },
        ],
      },
    ],
  },
];

export function getRaw(specs: unknown, key: string): unknown {
  return key.split(".").reduce<unknown>((acc, part) => {
    if (acc && typeof acc === "object") return (acc as Record<string, unknown>)[part];
    return undefined;
  }, specs);
}

function formatNumber(value: number): string {
  return new Intl.NumberFormat("en-US", { maximumFractionDigits: 2 }).format(value);
}

function toNumber(value: unknown): number | null {
  if (typeof value === "number") return Number.isFinite(value) ? value : null;
  if (typeof value === "string" && value.trim() !== "") {
    const parsed = Number(value);
    return Number.isFinite(parsed) ? parsed : null;
  }
  return null;
}

export function asList(value: unknown): string[] | null {
  if (Array.isArray(value)) return value.map((item) => String(item));
  return null;
}

export function formatValue(field: SpecField, value: unknown): string {
  if (value === undefined || value === null || value === "") return "—";
  const kind = field.kind ?? "text";

  if (kind === "list" || Array.isArray(value)) {
    const list = asList(value);
    return list ? list.join("، ") : String(value);
  }

  if (kind === "mm") {
    const n = toNumber(value);
    return n === null ? String(value) : `${formatNumber(n)} mm (${(n / 25.4).toFixed(2)} in)`;
  }

  if (kind === "g") {
    const n = toNumber(value);
    return n === null ? String(value) : `${formatNumber(n)} g (${(n / 28.3495).toFixed(2)} oz)`;
  }

  if (kind === "number") {
    const n = toNumber(value);
    if (n === null) return String(value);
    return field.unit ? `${formatNumber(n)} ${field.unit}` : formatNumber(n);
  }

  return String(value);
}

export type FlatRow = { groupTitle: string; sectionTitle?: string; field: SpecField };

export function flattenSpecRows(): FlatRow[] {
  const rows: FlatRow[] = [];
  for (const group of SPEC_GROUPS) {
    for (const section of group.sections) {
      for (const field of section.fields) {
        rows.push({ groupTitle: group.title, sectionTitle: section.title, field });
      }
    }
  }
  return rows;
}

/** شاخص محصولاتی که در این فیلد «برنده» هستند را برمی‌گرداند. */
export function winnerIndices(field: SpecField, values: unknown[]): Set<number> {
  const winners = new Set<number>();
  if (!field.better || values.length < 2) return winners;

  const numbers = values.map((value) => toNumber(value));
  const valid = numbers.filter((value): value is number => value !== null);
  if (valid.length < 2) return winners;
  if (new Set(valid).size < 2) return winners;

  const best = field.better === "higher" ? Math.max(...valid) : Math.min(...valid);
  numbers.forEach((value, index) => {
    if (value !== null && value === best) winners.add(index);
  });
  return winners;
}
