const FA_DIGITS = ["۰", "۱", "۲", "۳", "۴", "۵", "۶", "۷", "۸", "۹"];

/** ارقام لاتین را به فارسی تبدیل می‌کند (برای متن‌های توضیحی، نه جدول داده). */
export function toFaDigits(input: string | number): string {
  return String(input).replace(/[0-9]/g, (digit) => FA_DIGITS[Number(digit)]);
}

/** عدد با جداکننده‌ی هزارگان و ارقام لاتین (برای جدول مشخصات و بنچمارک). */
export function formatNumber(value: number | null | undefined): string {
  if (value === null || value === undefined || Number.isNaN(value)) return "—";
  return new Intl.NumberFormat("en-US", { maximumFractionDigits: 1 }).format(value);
}

/** عدد با ارقام فارسی و جداکننده (برای متن‌های رابط). */
export function formatFa(value: number | null | undefined): string {
  if (value === null || value === undefined || Number.isNaN(value)) return "—";
  return toFaDigits(new Intl.NumberFormat("en-US", { maximumFractionDigits: 1 }).format(value));
}

export function formatJalali(iso: string | null | undefined): string {
  if (!iso) return "—";
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return "—";
  return new Intl.DateTimeFormat("fa-IR", {
    year: "numeric",
    month: "long",
    day: "numeric",
  }).format(date);
}

export function releaseYear(iso: string | null | undefined): string {
  if (!iso) return "—";
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return "—";
  return toFaDigits(new Intl.DateTimeFormat("fa-IR", { year: "numeric" }).format(date));
}

export function unitLabel(unit: string | null): string {
  if (!unit) return "";
  const map: Record<string, string> = {
    pts: "امتیاز",
    h: "ساعت",
    mAh: "میلی‌آمپر‌ساعت",
    W: "وات",
    g: "گرم",
    GB: "گیگابایت",
  };
  return map[unit] ?? unit;
}

export const BUCKET_LABELS: Record<string, string> = {
  performance: "عملکرد",
  camera: "دوربین",
  battery: "باتری",
  display: "نمایشگر",
  other: "سایر",
};

export const DATA_STATUS_LABELS: Record<string, string> = {
  sample: "داده‌ی نمونه",
  unverified: "تاییدنشده",
  verified: "تاییدشده",
};
