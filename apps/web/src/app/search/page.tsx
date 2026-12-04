import type { Metadata } from "next";

import { Breadcrumbs } from "@/components/breadcrumbs";
import { DeviceCard } from "@/components/device-card";
import { EmptyState } from "@/components/empty-state";
import { SearchBox } from "@/components/search-box";
import { searchProducts } from "@/lib/api";
import { toFaDigits } from "@/lib/format";

export const metadata: Metadata = {
  title: "جستجو",
  robots: { index: false, follow: true },
};

type SearchParams = Promise<Record<string, string | string[] | undefined>>;

function first(value: string | string[] | undefined): string | undefined {
  return Array.isArray(value) ? value[0] : value;
}

export default async function SearchPage({ searchParams }: { searchParams: SearchParams }) {
  const sp = await searchParams;
  const query = (first(sp.q) ?? "").trim();
  const result = query ? await searchProducts(query, 30) : null;
  const items = result?.items ?? [];

  return (
    <div className="container-page py-8">
      <Breadcrumbs items={[{ href: "/", label: "خانه" }, { label: "جستجو" }]} />

      <header className="mb-6">
        <h1 className="font-heading text-3xl font-bold text-ink-900">جستجوی گوشی</h1>
        <div className="mt-4 max-w-xl">
          <SearchBox autoFocus />
        </div>
      </header>

      {query ? (
        <>
          <p className="mb-4 text-sm text-ink-500">
            {items.length > 0
              ? `${toFaDigits(items.length)} نتیجه برای «${query}»`
              : `نتیجه‌ای برای «${query}» پیدا نشد`}
          </p>
          {items.length > 0 ? (
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
              {items.map((product) => (
                <DeviceCard key={product.id} product={product} />
              ))}
            </div>
          ) : (
            <EmptyState
              title="نتیجه‌ای پیدا نشد"
              description="املای عبارت را بررسی کنید یا از فهرست گوشی‌ها استفاده کنید."
              actionHref="/phones"
              actionLabel="فهرست گوشی‌ها"
            />
          )}
        </>
      ) : (
        <EmptyState
          title="عبارت جستجو را وارد کنید"
          description="نام گوشی یا برند را بنویسید تا نتایج مرتبط نمایش داده شود."
          actionHref="/phones"
          actionLabel="مرور همهٔ گوشی‌ها"
        />
      )}
    </div>
  );
}
