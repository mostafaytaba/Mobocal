import type { Metadata } from "next";
import { notFound } from "next/navigation";

import { Breadcrumbs } from "@/components/breadcrumbs";
import { DeviceCard } from "@/components/device-card";
import { getChip } from "@/lib/api";
import { toFaDigits } from "@/lib/format";

export const revalidate = 300;

type Params = Promise<{ slug: string }>;

const CHIP_SPEC_LABELS: Record<string, string> = {
  gpu: "پردازندهٔ گرافیکی",
  cores: "تعداد هسته",
  process_nm: "فرایند ساخت",
};

function specLabel(key: string): string {
  return CHIP_SPEC_LABELS[key] ?? key;
}

function specValue(key: string, value: unknown): string {
  if (value === null || value === undefined) return "—";
  if (key === "process_nm") return `${toFaDigits(String(value))} نانومتر`;
  if (typeof value === "number") return toFaDigits(String(value));
  return String(value);
}

export async function generateMetadata({ params }: { params: Params }): Promise<Metadata> {
  const { slug } = await params;
  const chip = await getChip(slug);
  if (!chip) return { title: "تراشه پیدا نشد" };

  return {
    title: `تراشهٔ ${chip.name}`,
    description: `مشخصات تراشهٔ ${chip.name} و فهرست گوشی‌هایی که از آن استفاده می‌کنند.`,
    alternates: { canonical: `/chips/${chip.slug}` },
  };
}

export default async function ChipPage({ params }: { params: Params }) {
  const { slug } = await params;
  const chip = await getChip(slug);
  if (!chip) notFound();

  const specEntries = Object.entries(chip.specs ?? {});

  return (
    <div className="container-page py-8">
      <Breadcrumbs
        items={[
          { href: "/", label: "خانه" },
          { href: "/phones", label: "گوشی‌ها" },
          { label: chip.name },
        ]}
      />

      <header className="card p-6">
        <div className="text-sm text-ink-500">{chip.brand?.name ?? "تراشه"}</div>
        <h1 className="mt-1 font-heading text-3xl font-bold text-ink-900">
          <span className="ltr inline-block">{chip.name}</span>
        </h1>

        {specEntries.length > 0 ? (
          <dl className="mt-4 grid grid-cols-2 gap-x-6 gap-y-3 text-sm sm:grid-cols-4">
            {specEntries.map(([key, value]) => (
              <div key={key}>
                <dt className="text-xs text-ink-500">{specLabel(key)}</dt>
                <dd className="mt-0.5 font-medium text-ink-900">{specValue(key, value)}</dd>
              </div>
            ))}
          </dl>
        ) : null}
      </header>

      <section className="mt-8" aria-labelledby="chip-products-title">
        <h2 id="chip-products-title" className="mb-4 font-heading text-xl font-bold text-ink-900">
          گوشی‌های دارای این تراشه
        </h2>
        {chip.products.length > 0 ? (
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
            {chip.products.map((product) => (
              <DeviceCard key={product.id} product={product} />
            ))}
          </div>
        ) : (
          <p className="text-sm text-ink-500">هنوز گوشی‌ای با این تراشه ثبت نشده است.</p>
        )}
      </section>
    </div>
  );
}
