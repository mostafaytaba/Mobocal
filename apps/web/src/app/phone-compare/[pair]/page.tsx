import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";

import { Breadcrumbs } from "@/components/breadcrumbs";
import { DeviceThumb } from "@/components/device-thumb";
import { COMPARE_PALETTE, SpecCompare } from "@/components/spec-compare";
import { getProduct, getProducts } from "@/lib/api";
import { compareHref, fullSlug, phoneHref } from "@/lib/product";
import type { ProductDetail } from "@/lib/types";

export const revalidate = 300;

type Params = Promise<{ pair: string }>;

function splitPair(pair: string): [string, string] | null {
  const parts = pair.split("-vs-");
  if (parts.length < 2) return null;
  const a = parts[0];
  const b = parts.slice(1).join("-vs-");
  if (!a || !b) return null;
  return [a, b];
}

export async function generateStaticParams() {
  const list = await getProducts({ category: "phone", status: "available", limit: 100 });
  const items = list?.items ?? [];
  const params: Array<{ pair: string }> = [];
  for (let i = 0; i < items.length; i += 1) {
    for (let j = i + 1; j < items.length; j += 1) {
      params.push({ pair: `${fullSlug(items[i])}-vs-${fullSlug(items[j])}` });
    }
  }
  return params;
}

async function loadPair(pair: string): Promise<[ProductDetail, ProductDetail] | null> {
  const slugs = splitPair(pair);
  if (!slugs) return null;
  const [a, b] = await Promise.all([getProduct(slugs[0]), getProduct(slugs[1])]);
  if (!a || !b) return null;
  return [a, b];
}

export async function generateMetadata({ params }: { params: Params }): Promise<Metadata> {
  const { pair } = await params;
  const loaded = await loadPair(pair);
  if (!loaded) return { title: "مقایسه پیدا نشد" };
  const [a, b] = loaded;
  const url = `/phone-compare/${fullSlug(a)}-vs-${fullSlug(b)}`;
  const title = `${a.name} در برابر ${b.name}`;
  const description = `مقایسهٔ کامل مشخصات ${a.name} و ${b.name}: نمایشگر، طراحی، سخت‌افزار، دوربین، باتری و اتصالات.`;
  return {
    title,
    description,
    alternates: { canonical: url },
    openGraph: { type: "article", title, description, url },
  };
}

function PhoneCard({
  product,
  index,
}: {
  product: ProductDetail;
  index: 0 | 1;
}) {
  const palette = COMPARE_PALETTE[index];
  return (
    <Link
      href={phoneHref(product)}
      className="group flex items-center gap-3 rounded-lg border border-line p-3 transition-shadow hover:shadow-md"
      style={{ backgroundColor: palette.soft, borderTop: `3px solid ${palette.line}` }}
    >
      <DeviceThumb
        src={product.image_url}
        alt={product.name}
        sizes="56px"
        className="h-14 w-14 shrink-0 bg-surface/70"
      />
      <div className="min-w-0">
        <div className="flex items-center gap-1.5 text-xs" style={{ color: palette.ink }}>
          <span className="dot" style={{ backgroundColor: palette.line }} />
          {product.brand.name}
        </div>
        <div className="truncate font-heading text-base font-bold text-ink-900 group-hover:text-brand-600">
          {product.name}
        </div>
      </div>
    </Link>
  );
}

export default async function PhoneComparePage({ params }: { params: Params }) {
  const { pair } = await params;
  const loaded = await loadPair(pair);
  if (!loaded) notFound();
  const [a, b] = loaded;

  return (
    <div className="container-narrow py-8">
      <Breadcrumbs
        items={[
          { href: "/", label: "خانه" },
          { href: "/phones", label: "گوشی‌ها" },
          { label: "مقایسه" },
        ]}
      />

      <header className="rounded-xl border border-line bg-surface p-4 shadow-sm md:p-5">
        <div className="grid items-center gap-3 sm:grid-cols-[1fr_auto_1fr]">
          <PhoneCard product={a} index={0} />
          <div className="justify-self-center rounded-pill bg-gradient-to-l from-brand-600 to-brand-500 px-4 py-1 font-heading text-sm font-bold text-white shadow-sm">
            در برابر
          </div>
          <PhoneCard product={b} index={1} />
        </div>
      </header>

      <div className="sticky top-[4.25rem] z-30 mt-4 flex flex-wrap items-center gap-2 rounded-pill border border-line bg-surface/90 px-3 py-2 shadow-sm backdrop-blur md:top-20">
        <span className="text-xs font-medium text-ink-500">راهنما:</span>
        {[a, b].map((product, index) => (
          <span
            key={product.id}
            className="inline-flex items-center gap-1.5 rounded-pill px-2.5 py-1 text-xs font-semibold"
            style={{
              backgroundColor: COMPARE_PALETTE[index].soft,
              color: COMPARE_PALETTE[index].ink,
            }}
          >
            <span className="dot" style={{ backgroundColor: COMPARE_PALETTE[index].line }} />
            {product.name}
          </span>
        ))}
        <Link href={compareHref(b, a)} className="ms-auto text-xs font-medium text-brand-600 hover:text-brand-700">
          جابه‌جایی
        </Link>
      </div>

      <h1 className="sr-only">
        مقایسهٔ {a.name} و {b.name}
      </h1>

      <div className="mt-6">
        <SpecCompare a={a} b={b} />
      </div>

      <div className="mt-6">
        <Link href="/compare" className="btn-ghost">
          مقایسهٔ دیگر گوشی‌ها
        </Link>
      </div>
    </div>
  );
}
