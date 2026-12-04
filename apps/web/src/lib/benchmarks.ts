// Benchmark data and chart descriptors.
// Numeric values are currently pinned for the available phones and can later be
// read from the database; the output shape is what the widgets need.

export type BarSpec = {
  key: string;
  label: string;
  value: number;
  max: number;
  display: string;
};

type BarDef = { key: string; label: string; max: number };

const GEEKBENCH_DEFS: BarDef[] = [
  { key: "gb6_single", label: "Single-core score", max: 4000 },
  { key: "gb6_multi", label: "Multi-core score", max: 12000 },
  { key: "gb6_gpu", label: "Compute Score (GPU)", max: 32000 },
];

const ANTUTU_DEFS: BarDef[] = [
  { key: "antutu_total", label: "Total score", max: 4500000 },
  { key: "antutu_cpu", label: "CPU", max: 1300000 },
  { key: "antutu_gpu", label: "GPU", max: 1700000 },
  { key: "antutu_ux", label: "UX", max: 900000 },
  { key: "antutu_memory", label: "Memory", max: 550000 },
];

// Fallback values keyed by product slug. The primary source is each product's
// specs.benchmarks coming from the API; this table only backs legacy data.
const VALUES: Record<string, Record<string, number>> = {
  "galaxy-s24-ultra": {
    gb6_single: 2260,
    gb6_multi: 7080,
    gb6_gpu: 15800,
    antutu_total: 2080000,
    antutu_cpu: 475000,
    antutu_gpu: 890000,
    antutu_ux: 385000,
    antutu_memory: 330000,
  },
  "galaxy-s23-ultra": {
    gb6_single: 1930,
    gb6_multi: 5180,
    gb6_gpu: 10200,
    antutu_total: 1560000,
    antutu_cpu: 372000,
    antutu_gpu: 610000,
    antutu_ux: 320000,
    antutu_memory: 258000,
  },
};

type SpecsLike = Record<string, any> | undefined | null;

function valuesFor(slug: string, specs?: SpecsLike): Record<string, number> {
  const fromSpecs = specs?.benchmarks;
  const merged: Record<string, number> = { ...(VALUES[slug] ?? {}) };
  if (fromSpecs && typeof fromSpecs === "object") {
    for (const [key, value] of Object.entries(fromSpecs)) {
      const parsed = toNumber(value);
      if (parsed !== null) merged[key] = parsed;
    }
  }
  return merged;
}

function fmt(value: number): string {
  return new Intl.NumberFormat("en-US").format(value);
}

function buildBars(defs: BarDef[], slug: string, specs?: SpecsLike): BarSpec[] | null {
  const values = valuesFor(slug, specs);
  if (Object.keys(values).length === 0) return null;
  if (defs.every((def) => values[def.key] === undefined)) return null;
  return defs.map((def) => {
    const value = values[def.key] ?? 0;
    return { key: def.key, label: def.label, value, max: def.max, display: fmt(value) };
  });
}

export function geekbenchBars(slug: string, specs?: SpecsLike): BarSpec[] | null {
  return buildBars(GEEKBENCH_DEFS, slug, specs);
}

export function antutuBars(slug: string, specs?: SpecsLike): BarSpec[] | null {
  return buildBars(ANTUTU_DEFS, slug, specs);
}

function toNumber(value: unknown): number | null {
  if (typeof value === "number") return Number.isFinite(value) ? value : null;
  if (typeof value === "string" && value.trim() !== "") {
    const parsed = Number(value);
    return Number.isFinite(parsed) ? parsed : null;
  }
  return null;
}

export function brightnessBar(specs: Record<string, any>): BarSpec | null {
  const nits = toNumber(specs?.display?.brightness_nits);
  if (nits === null) return null;
  return {
    key: "brightness",
    label: "حداکثر روشنایی",
    value: nits,
    max: 3000,
    display: `${fmt(nits)} nits`,
  };
}

export function loudnessBar(specs: Record<string, any>): BarSpec | null {
  const raw = specs?.sound?.max_loudness;
  const db = typeof raw === "string" ? parseFloat(raw) : toNumber(raw);
  if (db === null || !Number.isFinite(db)) return null;
  return {
    key: "loudness",
    label: "حداکثر بلندی صدا",
    value: db,
    max: 100,
    display: `${db} dB`,
  };
}

export function batteryLifeBar(specs: Record<string, any>): BarSpec | null {
  const raw = specs?.battery?.general;
  const match = /(\d+):(\d+)/.exec(String(raw ?? ""));
  if (!match) {
    const hours = toNumber(raw);
    if (hours === null) return null;
    return {
      key: "battery_life",
      label: "عمر کلی باتری",
      value: hours,
      max: 34,
      display: `${hours} hr`,
    };
  }
  const hours = Number(match[1]) + Number(match[2]) / 60;
  return {
    key: "battery_life",
    label: "عمر کلی باتری",
    value: hours,
    max: 34,
    display: `${match[1]}:${match[2]} hr`,
  };
}

// ---------- NanoReview scores (0-100) ----------

const SCORE_DEFS: { key: string; label: string }[] = [
  { key: "display", label: "صفحه نمایش" },
  { key: "camera", label: "دوربین" },
  { key: "performance", label: "عملکرد" },
  { key: "gaming", label: "بازی" },
  { key: "battery", label: "باتری" },
  { key: "connectivity", label: "اتصالات" },
  { key: "overall", label: "امتیاز موبوکال" },
];

export function scoreBars(specs: Record<string, any> | undefined | null): BarSpec[] | null {
  const scores = specs?.scores;
  if (!scores || typeof scores !== "object") return null;
  const bars: BarSpec[] = [];
  for (const def of SCORE_DEFS) {
    const value = toNumber(scores[def.key]);
    if (value === null) continue;
    bars.push({
      key: def.key,
      label: def.label,
      value,
      max: 100,
      display: fmt(value),
    });
  }
  return bars.length > 0 ? bars : null;
}

// ---------- DxOMark (camera section) ----------

export type DxomarkData = {
  bars: BarSpec[];
  numbers: { key: string; label: string; display: string }[];
};

const DXOMARK_BARS: BarDef[] = [
  { key: "dxo_video", label: "Video quality", max: 200 },
  { key: "dxo_photo", label: "Photo quality", max: 200 },
  { key: "dxo_generic", label: "Generic main camera score", max: 200 },
];

const DXOMARK_NUMBERS: { key: string; label: string }[] = [
  { key: "dxo_bokeh", label: "Bokeh" },
  { key: "dxo_preview", label: "Preview" },
  { key: "dxo_zoom", label: "Zoom" },
];

const DXOMARK_SELFIE_BARS: BarDef[] = [
  { key: "dxo_selfie", label: "Selfie score", max: 200 },
  { key: "dxo_selfie_photo", label: "Photo quality", max: 200 },
  { key: "dxo_selfie_video", label: "Video quality", max: 200 },
];

const DXOMARK_VALUES: Record<string, Record<string, number>> = {
  "galaxy-s24-ultra": {
    dxo_video: 150,
    dxo_photo: 152,
    dxo_generic: 149,
    dxo_bokeh: 80,
    dxo_preview: 76,
    dxo_zoom: 148,
  },
  "galaxy-s23-ultra": {
    dxo_video: 137,
    dxo_photo: 140,
    dxo_generic: 138,
    dxo_bokeh: 74,
    dxo_preview: 70,
    dxo_zoom: 140,
  },
};

export function dxomark(slug: string, specs?: SpecsLike): DxomarkData | null {
  const values: Record<string, number> = { ...(DXOMARK_VALUES[slug] ?? {}) };
  const fromSpecs = specs?.benchmarks;
  if (fromSpecs && typeof fromSpecs === "object") {
    for (const [key, value] of Object.entries(fromSpecs)) {
      const parsed = toNumber(value);
      if (parsed !== null) values[key] = parsed;
    }
  }
  const bars = DXOMARK_BARS.filter((def) => values[def.key] !== undefined);
  const numbers = DXOMARK_NUMBERS.filter((def) => values[def.key] !== undefined);
  if (bars.length === 0 && numbers.length === 0) return null;
  return {
    bars: bars.map((def) => {
      const value = values[def.key];
      return { key: def.key, label: def.label, value, max: def.max, display: fmt(value) };
    }),
    numbers: numbers.map((def) => ({
      key: def.key,
      label: def.label,
      display: fmt(values[def.key]),
    })),
  };
}

export function dxoSelfie(slug: string, specs?: SpecsLike): DxomarkData | null {
  const values = valuesFor(slug, specs);
  const bars = DXOMARK_SELFIE_BARS.filter((def) => values[def.key] !== undefined).map((def) => {
    const value = values[def.key];
    return { key: def.key, label: def.label, value, max: def.max, display: fmt(value) };
  });
  if (bars.length === 0) return null;
  return { bars, numbers: [] };
}
