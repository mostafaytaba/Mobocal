import Link from "next/link";

import type { BrandBrief } from "@/lib/types";

export type PhoneFilters = {
  brand?: string;
  min_ram?: string;
  min_battery?: string;
  sort?: string;
  q?: string;
};

const RAM_OPTIONS = [4, 6, 8, 12, 16];
const BATTERY_OPTIONS = [4000, 4500, 5000, 5500, 6000];
const SORT_OPTIONS: Array<{ value: string; label: string }> = [
  { value: "newest", label: "جدیدترین" },
  { value: "oldest", label: "قدیمی‌ترین" },
  { value: "name", label: "نام (الفبا)" },
  { value: "name_desc", label: "نام (برعکس)" },
];

const controlClass =
  "h-10 w-full rounded-md border border-line bg-surface px-3 text-sm text-ink-900 focus:border-brand-500 focus:outline-none";

export function FilterForm({ brands, current }: { brands: BrandBrief[]; current: PhoneFilters }) {
  const hasFilter =
    Boolean(current.brand) ||
    Boolean(current.min_ram) ||
    Boolean(current.min_battery) ||
    Boolean(current.q) ||
    (current.sort && current.sort !== "newest");

  return (
    <form method="get" action="/phones" className="card p-4">
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
        <div className="lg:col-span-2">
          <label htmlFor="f-q" className="mb-1 block text-xs font-medium text-ink-500">
            جستجو در نام
          </label>
          <input
            id="f-q"
            name="q"
            type="search"
            defaultValue={current.q ?? ""}
            placeholder="مثلاً Galaxy S24"
            className={controlClass}
          />
        </div>

        <div>
          <label htmlFor="f-brand" className="mb-1 block text-xs font-medium text-ink-500">
            برند
          </label>
          <select id="f-brand" name="brand" defaultValue={current.brand ?? ""} className={controlClass}>
            <option value="">همهٔ برندها</option>
            {brands.map((brand) => (
              <option key={brand.id} value={brand.slug}>
                {brand.name}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label htmlFor="f-ram" className="mb-1 block text-xs font-medium text-ink-500">
            حداقل رم
          </label>
          <select id="f-ram" name="min_ram" defaultValue={current.min_ram ?? ""} className={controlClass}>
            <option value="">بدون محدودیت</option>
            {RAM_OPTIONS.map((ram) => (
              <option key={ram} value={ram}>
                {ram} گیگابایت
              </option>
            ))}
          </select>
        </div>

        <div>
          <label htmlFor="f-battery" className="mb-1 block text-xs font-medium text-ink-500">
            حداقل باتری
          </label>
          <select
            id="f-battery"
            name="min_battery"
            defaultValue={current.min_battery ?? ""}
            className={controlClass}
          >
            <option value="">بدون محدودیت</option>
            {BATTERY_OPTIONS.map((mah) => (
              <option key={mah} value={mah}>
                {mah} میلی‌آمپر‌ساعت
              </option>
            ))}
          </select>
        </div>
      </div>

      <div className="mt-3 flex flex-wrap items-end gap-3">
        <div className="w-full sm:w-48">
          <label htmlFor="f-sort" className="mb-1 block text-xs font-medium text-ink-500">
            ترتیب
          </label>
          <select id="f-sort" name="sort" defaultValue={current.sort ?? "newest"} className={controlClass}>
            {SORT_OPTIONS.map((option) => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
        </div>
        <button type="submit" className="btn-primary">
          اعمال فیلتر
        </button>
        {hasFilter ? (
          <Link href="/phones" className="btn-ghost">
            پاک کردن
          </Link>
        ) : null}
      </div>
    </form>
  );
}
