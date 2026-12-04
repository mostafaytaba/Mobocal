import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";

import { VersionBadge } from "@/components/badge";
import { Breadcrumbs } from "@/components/breadcrumbs";
import { getRankings, getTests } from "@/lib/api";
import { formatFa, formatNumber, toFaDigits, unitLabel } from "@/lib/format";
import { phoneHref } from "@/lib/product";

export const revalidate = 300;

type Params = Promise<{ test: string }>;

export async function generateMetadata({ params }: { params: Params }): Promise<Metadata> {
  const { test } = await params;
  const ranking = await getRankings(test, "phone", 50);
  if (!ranking) return { title: "رتبه‌بندی پیدا نشد" };

  return {
    title: `رتبه‌بندی ${ranking.test.name}`,
    description: `جدول رتبه‌بندی گوشی‌ها بر اساس ${ranking.test.name} از منبع ${ranking.test.source_name}.`,
    alternates: { canonical: `/rankings/${ranking.test.slug}` },
  };
}

export default async function RankingPage({ params }: { params: Params }) {
  const { test } = await params;
  const [ranking, tests] = await Promise.all([getRankings(test, "phone", 50), getTests()]);

  if (!ranking) notFound();

  return (
    <div className="container-page py-8">
      <Breadcrumbs
        items={[
          { href: "/", label: "خانه" },
          { href: "/rankings/antutu-v10-total", label: "رتبه‌بندی" },
          { label: ranking.test.name },
        ]}
      />

      <header className="mb-6">
        <h1 className="font-heading text-3xl font-bold text-ink-900">
          رتبه‌بندی <span className="ltr inline-block">{ranking.test.name}</span>
        </h1>
        <p className="mt-2 text-sm text-ink-500">
          منبع: <span className="ltr">{ranking.test.source_name}</span>
          {ranking.test.unit ? ` · واحد: ${unitLabel(ranking.test.unit)}` : ""}
          {ranking.test.higher_is_better ? " · امتیاز بالاتر بهتر است" : " · امتیاز کمتر بهتر است"}
        </p>
      </header>

      {tests && tests.length > 0 ? (
        <nav aria-label="انتخاب تست" className="mb-6 flex flex-wrap gap-2">
          {tests.map((item) => {
            const active = item.slug === ranking.test.slug;
            return (
              <Link
                key={item.slug}
                href={`/rankings/${item.slug}`}
                className={`rounded-pill px-3 py-1.5 text-xs font-medium transition-colors ${
                  active
                    ? "bg-brand-600 text-white"
                    : "bg-page text-ink-700 hover:bg-brand-50 hover:text-brand-700"
                }`}
              >
                <span className="ltr">{item.name}</span>
              </Link>
            );
          })}
        </nav>
      ) : null}

      <div className="card overflow-x-auto">
        <table className="w-full min-w-[560px] text-sm">
          <caption className="sr-only">{`رتبه‌بندی ${ranking.test.name}`}</caption>
          <thead>
            <tr className="border-b border-line bg-surface-raised text-xs text-ink-500">
              <th scope="col" className="w-16 px-4 py-3 text-right font-medium">
                رتبه
              </th>
              <th scope="col" className="px-4 py-3 text-right font-medium">
                گوشی
              </th>
              <th scope="col" className="px-4 py-3 text-right font-medium">
                امتیاز موبوکال
              </th>
              <th scope="col" className="px-4 py-3 text-left font-medium">
                نتیجه
              </th>
            </tr>
          </thead>
          <tbody>
            {ranking.items.map((item) => (
              <tr key={item.product.id} className="border-b border-line last:border-0">
                <td className="px-4 py-3">
                  <span className="num flex h-7 w-7 items-center justify-center rounded-full bg-brand-50 text-xs font-bold text-brand-700">
                    {toFaDigits(item.rank)}
                  </span>
                </td>
                <td className="px-4 py-3">
                  <Link
                    href={phoneHref(item.product)}
                    className="font-medium text-ink-900 hover:text-brand-600"
                  >
                    {item.product.name}
                  </Link>
                  <div className="text-xs text-ink-500">{item.product.brand.name}</div>
                </td>
                <td className="num px-4 py-3 text-ink-700">
                  {item.product.score === null ? "—" : formatFa(item.product.score)}
                </td>
                <td className="px-4 py-3 text-left">
                  <span className="num font-heading text-base font-bold text-ink-900">
                    {formatNumber(item.value)}
                  </span>
                  {ranking.test.unit ? (
                    <span className="ms-1 text-xs text-ink-500">{unitLabel(ranking.test.unit)}</span>
                  ) : null}
                  <span className="ms-2 inline-block align-middle">
                    <VersionBadge version={item.version} />
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
