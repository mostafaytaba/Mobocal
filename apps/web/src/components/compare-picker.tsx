"use client";

import { useRouter } from "next/navigation";
import Image from "next/image";
import { useMemo, useState } from "react";

export type PickerItem = {
  id: number;
  slug: string;
  fullSlug: string;
  name: string;
  brand: string;
  image?: string | null;
};

export function ComparePicker({
  items,
  selected,
  max = 2,
}: {
  items: PickerItem[];
  selected: number[];
  max?: number;
}) {
  const router = useRouter();
  const [query, setQuery] = useState("");
  const [chosen, setChosen] = useState<number[]>(selected);

  const filtered = useMemo(() => {
    const term = query.trim().toLowerCase();
    if (!term) return items;
    return items.filter(
      (item) =>
        item.name.toLowerCase().includes(term) ||
        item.brand.toLowerCase().includes(term) ||
        item.slug.includes(term),
    );
  }, [items, query]);

  function toggle(id: number) {
    setChosen((prev) => {
      if (prev.includes(id)) return prev.filter((value) => value !== id);
      if (prev.length >= max) return prev;
      return [...prev, id];
    });
  }

  function apply() {
    if (chosen.length < 2) return;
    const slugs = chosen
      .map((id) => items.find((item) => item.id === id)?.fullSlug)
      .filter((value): value is string => Boolean(value));
    if (slugs.length < 2) return;
    router.push(`/phone-compare/${slugs[0]}-vs-${slugs[1]}`);
  }

  return (
    <section className="card p-4" aria-labelledby="compare-picker-title">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h2 id="compare-picker-title" className="font-heading text-base font-bold text-ink-900">
          دستگاه‌ها را انتخاب کنید
        </h2>
        <span className="text-xs text-ink-500">
          {chosen.length} از {max} انتخاب شده
        </span>
      </div>

      <input
        type="search"
        value={query}
        onChange={(event) => setQuery(event.target.value)}
        placeholder="جستجوی گوشی برای مقایسه…"
        className="mt-3 h-10 w-full rounded-md border border-line bg-surface px-3 text-sm focus:border-brand-500 focus:outline-none"
        aria-label="جستجو در فهرست گوشی‌ها"
      />

      <ul className="mt-3 grid max-h-64 gap-1 overflow-y-auto sm:grid-cols-2 lg:grid-cols-3">
        {filtered.map((item) => {
          const isChosen = chosen.includes(item.id);
          const disabled = !isChosen && chosen.length >= max;
          return (
            <li key={item.id}>
              <label
                className={`flex cursor-pointer items-center gap-2 rounded-md border px-3 py-2 text-sm transition-colors ${
                  isChosen
                    ? "border-brand-500 bg-brand-50 text-brand-700"
                    : "border-line hover:bg-page"
                } ${disabled ? "cursor-not-allowed opacity-50" : ""}`}
              >
                <input
                  type="checkbox"
                  checked={isChosen}
                  disabled={disabled}
                  onChange={() => toggle(item.id)}
                  className="h-4 w-4 accent-[var(--brand-600)]"
                />
                {item.image ? (
                  <span className="relative h-9 w-9 shrink-0 overflow-hidden rounded bg-page">
                    <Image
                      src={item.image}
                      alt=""
                      fill
                      sizes="36px"
                      className="object-contain"
                    />
                  </span>
                ) : null}
                <span className="truncate">
                  <span className="text-xs text-ink-500">{item.brand}</span>{" "}
                  <span className="font-medium text-ink-900">{item.name}</span>
                </span>
              </label>
            </li>
          );
        })}
      </ul>

      <div className="mt-3 flex items-center gap-3">
        <button type="button" onClick={apply} disabled={chosen.length < 2} className="btn-primary">
          مقایسه
        </button>
        {chosen.length > 0 ? (
          <button type="button" onClick={() => setChosen([])} className="btn-ghost">
            پاک کردن انتخاب
          </button>
        ) : null}
      </div>
    </section>
  );
}
