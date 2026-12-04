import type { Metadata } from "next";

import { Breadcrumbs } from "@/components/breadcrumbs";
import { DeviceCard } from "@/components/device-card";
import { EmptyState } from "@/components/empty-state";
import { getProducts } from "@/lib/api";
import { toFaDigits } from "@/lib/format";

export const revalidate = 300;

export const metadata: Metadata = {
  title: "فهرست گوشی‌ها",
  description: "فهرست گوشی‌های هوشمند با مشخصات کامل فنی.",
  alternates: { canonical: "/phones" },
};

type SearchParams = Promise<Record<string, string | string[] | undefined>>;

function first(value: string | string[] | undefined): string | undefined {
  return Array.isArray(value) ? value[0] : value;
}

export default async function PhonesPage({ searchParams }: { searchParams: SearchParams }) {
  const sp = await searchParams;
  const q = first(sp.q)?.trim();

  const list = await getProducts({ category: "phone", status: "available", q, limit: 100 });
  const items = list?.items ?? [];

  return (
    <div className="container-narrow py-8">
      <Breadcrumbs items={[{ href: "/", label: "خانه" }, { label: "گوشی‌ها" }]} />

      <header className="mb-6">
        <h1 className="font-heading text-3xl font-bold text-ink-900">فهرست گوشی‌ها</h1>
        <p className="mt-2 max-w-2xl text-sm leading-6 text-ink-500">
          گوشی‌ها را مرور کنید و برای دیدن مشخصات کامل فنی روی هرکدام بزنید.
        </p>
      </header>

      <p className="text-sm text-ink-500">
        {items.length > 0 ? `${toFaDigits(items.length)} گوشی نمایش داده شد` : "نتیجه‌ای یافت نشد"}
      </p>

      {items.length > 0 ? (
        <div className="mt-3 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
          {items.map((product) => (
            <DeviceCard key={product.id} product={product} />
          ))}
        </div>
      ) : (
        <div className="mt-3">
          <EmptyState
            title="گوشی‌ای پیدا نشد"
            description="عبارت جستجو را تغییر دهید."
            actionHref="/phones"
            actionLabel="نمایش همه"
          />
        </div>
      )}
    </div>
  );
}
