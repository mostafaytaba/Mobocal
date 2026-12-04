import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";

import { Breadcrumbs } from "@/components/breadcrumbs";
import { DeviceThumb } from "@/components/device-thumb";
import { GROUP_ICONS, SpecDetail } from "@/components/spec-detail";
import { getProduct, getProducts } from "@/lib/api";
import { compareHref, fullSlug, phoneHref } from "@/lib/product";
import { site } from "@/lib/site";
import { SPEC_GROUPS } from "@/lib/specs";

export const revalidate = 300;

type Params = Promise<{ slug: string }>;

export async function generateStaticParams() {
  const list = await getProducts({ category: "phone", status: "available", limit: 100 });
  return (list?.items ?? []).map((item) => ({ slug: fullSlug(item) }));
}

export async function generateMetadata({ params }: { params: Params }): Promise<Metadata> {
  const { slug } = await params;
  const product = await getProduct(slug);
  if (!product) return { title: "گوشی پیدا نشد" };

  const url = `/phone/${fullSlug(product)}`;
  const description = `مشخصات کامل ${product.name}: نمایشگر، طراحی، سخت‌افزار، حافظه، دوربین، باتری و اتصالات.`;
  return {
    title: `${product.name} — مشخصات فنی کامل`,
    description,
    alternates: { canonical: url },
    openGraph: {
      type: "article",
      title: `${product.name} — مشخصات فنی کامل`,
      description,
      url,
      images: product.image_url ? [{ url: product.image_url, alt: product.name }] : undefined,
    },
  };
}

function Tile({ label, value }: { label: string; value: string }) {
  return (
    <div className="spec-tile">
      <div className="text-[11px] text-ink-500">{label}</div>
      <div className="num mt-1 font-heading text-sm font-bold text-ink-900">{value}</div>
    </div>
  );
}

export default async function PhoneDetailPage({ params }: { params: Params }) {
  const { slug } = await params;
  const [product, list] = await Promise.all([
    getProduct(slug),
    getProducts({ category: "phone", status: "available", limit: 100 }),
  ]);

  if (!product) notFound();

  const specs = product.specs;
  const chipset = specs?.hardware?.chipset as string | undefined;
  const displaySize = specs?.display?.size_in as number | undefined;
  const refresh = specs?.display?.refresh_hz as number | undefined;
  const battery = specs?.battery?.capacity_mah as number | undefined;
  const weight = specs?.design?.weight_g as number | undefined;
  const cameraMp = specs?.camera?.matrix_mp as number | undefined;
  const waterproof = specs?.design?.waterproof as string | undefined;

  const rivals = (list?.items ?? []).filter((item) => item.id !== product.id);
  const rival = rivals[0];

  const jsonLd = {
    "@context": "https://schema.org",
    "@type": "Product",
    name: product.name,
    brand: { "@type": "Brand", name: product.brand.name },
    category: product.category.name_fa,
    url: `${site.url}/phone/${fullSlug(product)}`,
    image: product.image_url ? `${site.url}${product.image_url}` : undefined,
  };

  return (
    <div className="container-narrow py-8">
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }}
      />

      <Breadcrumbs
        items={[
          { href: "/", label: "خانه" },
          { href: "/phones", label: "گوشی‌ها" },
          { label: product.name },
        ]}
      />

      <header className="relative overflow-hidden rounded-xl border border-line bg-gradient-to-bl from-brand-50 via-surface to-surface p-5 shadow-sm md:p-7">
        <span
          aria-hidden
          className="hero-glow -top-16 end-0 h-48 w-48 bg-brand-500 opacity-40"
        />
        <div className="relative grid items-center gap-6 md:grid-cols-[200px_minmax(0,1fr)]">
          <div className="mx-auto w-full max-w-[200px] rounded-xl border border-line bg-gradient-to-b from-surface to-page p-3 shadow-sm">
            <DeviceThumb
              src={product.image_url}
              alt={product.name}
              sizes="200px"
              priority
              className="aspect-[3/4] w-full bg-transparent"
            />
          </div>

          <div>
            <div className="flex flex-wrap items-center gap-2">
              <span className="chip-neutral">{product.brand.name}</span>
              {waterproof ? <span className="chip-neutral">{waterproof}</span> : null}
            </div>
            <h1 className="mt-2 font-heading text-2xl font-bold text-ink-900 md:text-3xl">
              {product.name}
            </h1>
            {chipset ? (
              <p className="ltr mt-1 text-sm text-ink-500">{chipset}</p>
            ) : null}

            <div className="mt-4 grid grid-cols-2 gap-2 sm:grid-cols-4">
              <Tile
                label="نمایشگر"
                value={`${displaySize ?? "—"} in${refresh ? ` · ${refresh}Hz` : ""}`}
              />
              <Tile label="باتری" value={battery ? `${battery} mAh` : "—"} />
              <Tile label="دوربین" value={cameraMp ? `${cameraMp} MP` : "—"} />
              <Tile label="وزن" value={weight ? `${weight} g` : "—"} />
            </div>

            <div className="mt-5 flex flex-wrap gap-3">
              {rival ? (
                <Link href={compareHref(product, rival)} className="btn-primary">
                  مقایسه با {rival.name}
                </Link>
              ) : null}
              <Link href="/phones" className="btn-secondary">
                فهرست گوشی‌ها
              </Link>
            </div>
          </div>
        </div>
      </header>

      <div className="mt-8 grid gap-8 lg:grid-cols-[210px_minmax(0,1fr)]">
        <aside className="hidden lg:block">
          <nav
            aria-label="فهرست بخش‌های مشخصات"
            className="sticky top-24 rounded-xl border border-line bg-surface p-2 shadow-sm"
          >
            <div className="px-3 py-2 text-xs font-bold text-ink-500">بخش‌ها</div>
            <ul className="space-y-0.5">
              {SPEC_GROUPS.map((group) => (
                <li key={group.key}>
                  <a href={`#spec-${group.key}`} className="toc-link">
                    <span className="text-brand-600">{GROUP_ICONS[group.key]}</span>
                    {group.title}
                  </a>
                </li>
              ))}
            </ul>
          </nav>
        </aside>

        <div>
          <h2 className="mb-4 font-heading text-xl font-bold text-ink-900">مشخصات فنی</h2>
          <SpecDetail product={product} />
        </div>
      </div>

      {rival ? (
        <div className="mt-8 flex flex-col items-start justify-between gap-3 rounded-xl border border-line bg-gradient-to-l from-brand-50 to-surface p-5 sm:flex-row sm:items-center">
          <p className="text-sm text-ink-700">
            این گوشی را با{" "}
            <Link
              href={phoneHref(rival)}
              className="font-semibold text-brand-600 hover:text-brand-700"
            >
              {rival.name}
            </Link>{" "}
            مقایسه کنید.
          </p>
          <Link href={compareHref(product, rival)} className="btn-primary">
            شروع مقایسه
          </Link>
        </div>
      ) : null}
    </div>
  );
}
