import type { Metadata } from "next";

import { Breadcrumbs } from "@/components/breadcrumbs";
import { ComparePicker, type PickerItem } from "@/components/compare-picker";
import { EmptyState } from "@/components/empty-state";
import { getProducts } from "@/lib/api";
import { fullSlug } from "@/lib/product";

export const revalidate = 300;

export const metadata: Metadata = {
  title: "مقایسهٔ گوشی‌ها",
  description: "دو گوشی را انتخاب کنید تا مشخصات کامل‌شان را کنار هم و با مشخص‌شدن برندهٔ هر بخش ببینید.",
  alternates: { canonical: "/compare" },
};

export default async function ComparePage() {
  const list = await getProducts({ category: "phone", status: "available", limit: 100 });
  const items = list?.items ?? [];

  const pickerItems: PickerItem[] = items.map((item) => ({
    id: item.id,
    slug: item.slug,
    fullSlug: fullSlug(item),
    name: item.name,
    brand: item.brand.name,
    image: item.image_url,
  }));

  return (
    <div className="container-narrow py-8">
      <Breadcrumbs items={[{ href: "/", label: "خانه" }, { label: "مقایسه" }]} />

      <header className="mb-6">
        <h1 className="font-heading text-3xl font-bold text-ink-900">مقایسهٔ گوشی‌ها</h1>
        <p className="mt-2 max-w-2xl text-sm leading-6 text-ink-500">
          دو گوشی را انتخاب کنید تا مشخصات کامل را کنار هم و با مشخص‌شدن برندهٔ هر بخش ببینید.
        </p>
      </header>

      {pickerItems.length >= 2 ? (
        <ComparePicker items={pickerItems} selected={[]} max={2} />
      ) : (
        <EmptyState
          title="برای مقایسه حداقل دو گوشی لازم است"
          description="فعلاً گوشی کافی برای مقایسه ثبت نشده است."
          actionHref="/phones"
          actionLabel="مرور گوشی‌ها"
        />
      )}
    </div>
  );
}
