import Link from "next/link";

import { DeviceCard } from "@/components/device-card";
import { EmptyState } from "@/components/empty-state";
import { getProducts } from "@/lib/api";
import { compareHref } from "@/lib/product";
import { site } from "@/lib/site";

export const revalidate = 300;

const HIGHLIGHTS = [
  {
    title: "مشخصات کامل",
    text: "نمایشگر، طراحی، سخت‌افزار، حافظه، دوربین، باتری و اتصالات در یک نگاه.",
  },
  {
    title: "دادهٔ دقیق",
    text: "مقادیر و واحدها استاندارد و انگلیسی، با برچسب‌های فارسی خوانا.",
  },
  {
    title: "مقایسهٔ رنگی",
    text: "هر گوشی رنگ اختصاصی دارد تا در جدول مقایسه گم نشود.",
  },
];

export default async function HomePage() {
  const list = await getProducts({ category: "phone", status: "available", limit: 100 });
  const items = list?.items ?? [];
  const [first, second] = items;

  const websiteJsonLd = {
    "@context": "https://schema.org",
    "@type": "WebSite",
    name: site.name,
    url: site.url,
    inLanguage: "fa-IR",
    potentialAction: {
      "@type": "SearchAction",
      target: `${site.url}/search?q={search_term_string}`,
      "query-input": "required name=search_term_string",
    },
  };

  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(websiteJsonLd) }}
      />

      <section className="relative overflow-hidden border-b border-line bg-surface">
        <span
          aria-hidden
          className="hero-glow -top-24 start-1/4 h-72 w-72 bg-brand-500"
        />
        <span
          aria-hidden
          className="hero-glow -bottom-24 end-1/4 h-72 w-72"
          style={{ backgroundColor: "var(--cmp-b)" }}
        />

        <div className="container-narrow relative grid items-center gap-12 py-14 md:grid-cols-[1.1fr_1fr] md:py-20">
          <div>
            <span className="chip">مرجع فارسی مشخصات گوشی</span>
            <h1 className="mt-5 font-heading text-4xl font-bold leading-[1.15] text-ink-900 md:text-5xl">
              مشخصات فنی گوشی‌ها را
              <span className="bg-gradient-to-l from-brand-600 to-brand-500 bg-clip-text text-transparent">
                {" "}
                کامل و دقیق{" "}
              </span>
              ببینید
            </h1>
            <p className="mt-5 max-w-xl text-base leading-8 text-ink-500">
              موبوکال مشخصات کامل هر گوشی را در دسته‌های نمایشگر، طراحی، سخت‌افزار، حافظه، نرم‌افزار،
              باتری، دوربین، شبکه و صدا نشان می‌دهد تا پیش از خرید، انتخاب آگاهانه‌تری داشته باشید.
            </p>
            <div className="mt-7 flex flex-wrap gap-3">
              <Link href="/phones" className="btn-primary">
                فهرست گوشی‌ها
              </Link>
              <Link href="/compare" className="btn-secondary">
                مقایسهٔ گوشی‌ها
              </Link>
            </div>
          </div>

          {first && second ? (
            <div className="card relative mx-auto w-full max-w-md overflow-hidden p-5 shadow-lg">
              <div className="mb-4 flex items-center justify-between">
                <span className="font-heading text-sm font-bold text-ink-900">مقایسهٔ سریع</span>
                <span className="chip-neutral">۲ گوشی</span>
              </div>
              <div className="space-y-3">
                <div className="flex items-center gap-3 rounded-lg border border-line bg-surface p-3">
                  <span className="dot" style={{ backgroundColor: "var(--cmp-a)" }} />
                  <span className="min-w-0 flex-1 truncate text-sm font-medium text-ink-900">
                    {first.name}
                  </span>
                </div>
                <div className="flex items-center gap-3 rounded-lg border border-line bg-surface p-3">
                  <span className="dot" style={{ backgroundColor: "var(--cmp-b)" }} />
                  <span className="min-w-0 flex-1 truncate text-sm font-medium text-ink-900">
                    {second.name}
                  </span>
                </div>
              </div>
              <Link href={compareHref(first, second)} className="btn-primary mt-4 w-full">
                مقایسه کن
              </Link>
            </div>
          ) : (
            <div className="card grid gap-4 p-6 sm:grid-cols-3 md:p-8">
              {HIGHLIGHTS.map((item) => (
                <div key={item.title}>
                  <div className="font-heading text-sm font-bold text-brand-700">{item.title}</div>
                  <p className="mt-1 text-xs leading-6 text-ink-500">{item.text}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      </section>

      <section className="container-narrow py-12" aria-labelledby="highlights-title">
        <h2 id="highlights-title" className="sr-only">
          ویژگی‌ها
        </h2>
        <div className="grid gap-4 sm:grid-cols-3">
          {HIGHLIGHTS.map((item) => (
            <div key={item.title} className="card p-5">
              <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-brand-50 text-brand-600">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" aria-hidden>
                  <path
                    d="M20 6 9 17l-5-5"
                    stroke="currentColor"
                    strokeWidth="2"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                  />
                </svg>
              </div>
              <h3 className="mt-3 font-heading text-base font-bold text-ink-900">{item.title}</h3>
              <p className="mt-1 text-sm leading-6 text-ink-500">{item.text}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="container-narrow pb-12" aria-labelledby="phones-title">
        <div className="mb-6 flex items-end justify-between gap-4">
          <div>
            <h2 id="phones-title" className="font-heading text-2xl font-bold text-ink-900">
              گوشی‌ها
            </h2>
            <p className="mt-1 text-sm text-ink-500">برای دیدن مشخصات کامل روی هر گوشی بزنید.</p>
          </div>
          <Link
            href="/phones"
            className="hidden shrink-0 text-sm font-medium text-brand-600 hover:text-brand-700 sm:block"
          >
            همهٔ گوشی‌ها
          </Link>
        </div>

        {items.length > 0 ? (
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {items.map((product) => (
              <DeviceCard key={product.id} product={product} />
            ))}
          </div>
        ) : (
          <EmptyState
            title="هنوز گوشی‌ای ثبت نشده است"
            description="پس از افزودن گوشی‌ها، این بخش پر می‌شود."
            actionHref="/phones"
            actionLabel="فهرست گوشی‌ها"
          />
        )}
      </section>
    </>
  );
}
