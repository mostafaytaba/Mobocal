import { Fragment } from "react";

import { GROUP_ICONS } from "@/components/spec-icons";
import {
  antutuBars,
  batteryLifeBar,
  brightnessBar,
  dxomark,
  dxoSelfie,
  geekbenchBars,
  loudnessBar,
  scoreBars,
  type BarSpec,
  type DxomarkData,
} from "@/lib/benchmarks";
import { SPEC_GROUPS, asList, formatValue, getRaw, winnerIndices } from "@/lib/specs";
import type { ProductDetail } from "@/lib/types";

export const COMPARE_PALETTE = [
  { line: "var(--cmp-a)", soft: "var(--cmp-a-soft)", ink: "var(--cmp-a-ink)" },
  { line: "var(--cmp-b)", soft: "var(--cmp-b-soft)", ink: "var(--cmp-b-ink)" },
] as const;

// These fields are not shown in the table; they appear as progress bars under the section.
const PROGRESS_KEYS = new Set([
  "display.brightness_nits",
  "battery.general",
  "sound.max_loudness",
]);

function hasValue(value: unknown): boolean {
  if (value === undefined || value === null || value === "") return false;
  if (Array.isArray(value) && value.length === 0) return false;
  return true;
}

function BarTrack({ bar, color }: { bar: BarSpec | null; color: string }) {
  const width =
    bar && bar.max > 0 ? Math.max(2, Math.min(100, Math.round((bar.value / bar.max) * 100))) : 0;
  return (
    <div
      dir="ltr"
      className="h-2.5 w-full overflow-hidden rounded-pill ring-1 ring-inset ring-line/70"
      style={{ backgroundColor: "color-mix(in srgb, var(--ink-900) 7%, transparent)" }}
    >
      {bar ? (
        <div
          className="h-full rounded-pill"
          style={{
            width: `${width}%`,
            backgroundImage: `linear-gradient(90deg, ${color}, ${color})`,
            boxShadow: `0 0 14px -3px ${color}`,
          }}
        />
      ) : null}
    </div>
  );
}

function NamedBar({
  bar,
  palette,
  name,
  size = "sm",
}: {
  bar: BarSpec | null;
  palette: (typeof COMPARE_PALETTE)[number];
  name: string;
  size?: "sm" | "lg";
}) {
  return (
    <div className="space-y-1.5">
      <div className="flex items-baseline justify-between gap-2">
        <span className="flex min-w-0 items-center gap-1.5 text-[11px] text-ink-500">
          <span className="dot" style={{ backgroundColor: palette.line }} />
          <span className="truncate">{name}</span>
        </span>
        <span
          className={
            size === "lg"
              ? "num shrink-0 text-base font-extrabold"
              : "num shrink-0 text-xs font-bold"
          }
          style={{ color: palette.ink }}
        >
          {bar ? bar.display : "—"}
        </span>
      </div>
      <BarTrack bar={bar} color={palette.line} />
    </div>
  );
}

type PairRowData = { key: string; label: string; a: BarSpec | null; b: BarSpec | null };

function PairRow({
  label,
  a,
  b,
  nameA,
  nameB,
}: PairRowData & { nameA: string; nameB: string }) {
  return (
    <div className="space-y-1.5">
      {label ? <span className="block text-[11px] font-medium text-ink-500">{label}</span> : null}
      <NamedBar bar={a} palette={COMPARE_PALETTE[0]} name={nameA} />
      <NamedBar bar={b} palette={COMPARE_PALETTE[1]} name={nameB} />
    </div>
  );
}

function zipBars(aBars: BarSpec[] | null, bBars: BarSpec[] | null): PairRowData[] {
  const order: string[] = [];
  const rows = new Map<string, PairRowData>();
  const add = (bar: BarSpec, side: "a" | "b") => {
    let row = rows.get(bar.key);
    if (!row) {
      row = { key: bar.key, label: bar.label, a: null, b: null };
      rows.set(bar.key, row);
      order.push(bar.key);
    }
    row[side] = bar;
  };
  for (const bar of aBars ?? []) add(bar, "a");
  for (const bar of bBars ?? []) add(bar, "b");
  return order.map((key) => rows.get(key)!);
}

function BarsCard({
  title,
  rows,
  nameA,
  nameB,
}: {
  title: string;
  rows: PairRowData[];
  nameA: string;
  nameB: string;
}) {
  if (rows.length === 0) return null;
  return (
    <div className="border-t border-line bg-page/40 px-4 py-4">
      <div className="rounded-xl border border-line bg-surface p-4">
        <h4 className="mb-3 font-heading text-sm font-bold text-ink-900">{title}</h4>
        <div className="space-y-3.5">
          {rows.map(({ key, ...row }) => (
            <PairRow key={key} {...row} nameA={nameA} nameB={nameB} />
          ))}
        </div>
      </div>
    </div>
  );
}

function MetricPair({
  a,
  b,
  getBar,
}: {
  a: ProductDetail;
  b: ProductDetail;
  getBar: (product: ProductDetail) => BarSpec | null;
}) {
  const aBar = getBar(a);
  const bBar = getBar(b);
  if (!aBar && !bBar) return null;
  return (
    <BarsCard
      title={aBar?.label ?? bBar!.label}
      rows={[{ key: "metric", label: "", a: aBar, b: bBar }]}
      nameA={a.name}
      nameB={b.name}
    />
  );
}

function ScoreTile({
  label,
  a,
  b,
  nameA,
  nameB,
}: {
  label: string;
  a: BarSpec | null;
  b: BarSpec | null;
  nameA: string;
  nameB: string;
}) {
  return (
    <div className="rounded-xl border border-line bg-surface p-3">
      <span className="mb-2 block font-heading text-xs font-bold text-ink-700">{label}</span>
      <div className="space-y-2.5">
        <NamedBar bar={a} palette={COMPARE_PALETTE[0]} name={nameA} />
        <NamedBar bar={b} palette={COMPARE_PALETTE[1]} name={nameB} />
      </div>
    </div>
  );
}

function OverallScore({
  scoreA,
  scoreB,
  nameA,
  nameB,
}: {
  scoreA: BarSpec | null;
  scoreB: BarSpec | null;
  nameA: string;
  nameB: string;
}) {
  const items = [
    { bar: scoreA, palette: COMPARE_PALETTE[0] as (typeof COMPARE_PALETTE)[number], name: nameA },
    { bar: scoreB, palette: COMPARE_PALETTE[1] as (typeof COMPARE_PALETTE)[number], name: nameB },
  ];
  return (
    <div className="border-t border-line bg-page/40 px-4 py-4">
      <div className="rounded-xl border border-line bg-surface p-4">
        <h4 className="mb-3 font-heading text-sm font-bold text-ink-900">امتیاز کلی موبوکال</h4>
        <div className="space-y-3">
          {items.map(({ bar, palette, name }, index) => (
            <NamedBar key={index} bar={bar} palette={palette} name={name} size="lg" />
          ))}
        </div>
      </div>
    </div>
  );
}

function ScoresCompare({ a, b }: { a: ProductDetail; b: ProductDetail }) {
  const barsA = scoreBars(a.specs) ?? [];
  const barsB = scoreBars(b.specs) ?? [];
  const overallA = barsA.find((bar) => bar.key === "overall") ?? null;
  const overallB = barsB.find((bar) => bar.key === "overall") ?? null;
  const rows = zipBars(
    barsA.filter((bar) => bar.key !== "overall"),
    barsB.filter((bar) => bar.key !== "overall"),
  );
  if (rows.length === 0 && !overallA && !overallB) return null;

  return (
    <section className="card overflow-hidden" aria-labelledby="cmp-scores">
      <div className="section-head">
        <span className="section-icon">{GROUP_ICONS.scores}</span>
        <h2 id="cmp-scores" className="font-heading text-base font-bold text-ink-900">
          امتیاز موبوکال
        </h2>
      </div>
      <div className="grid gap-3 px-4 py-4 sm:grid-cols-2">
        {rows.map(({ key, ...row }) => (
          <ScoreTile key={key} {...row} nameA={a.name} nameB={b.name} />
        ))}
      </div>
      {overallA || overallB ? (
        <OverallScore scoreA={overallA} scoreB={overallB} nameA={a.name} nameB={b.name} />
      ) : null}
    </section>
  );
}

function DxoPair({ a, b }: { a: ProductDetail; b: ProductDetail }) {
  return (
    <DxoCompare
      title="DxOMark"
      dataA={dxomark(a.slug, a.specs)}
      dataB={dxomark(b.slug, b.specs)}
      nameA={a.name}
      nameB={b.name}
    />
  );
}

function DxoSelfiePair({ a, b }: { a: ProductDetail; b: ProductDetail }) {
  return (
    <DxoCompare
      title="DxOMark — دوربین سلفی"
      dataA={dxoSelfie(a.slug, a.specs)}
      dataB={dxoSelfie(b.slug, b.specs)}
      nameA={a.name}
      nameB={b.name}
    />
  );
}

function DxoCompare({
  title,
  dataA,
  dataB,
  nameA,
  nameB,
}: {
  title: string;
  dataA: DxomarkData | null;
  dataB: DxomarkData | null;
  nameA: string;
  nameB: string;
}) {
  if (!dataA && !dataB) return null;
  const rows = zipBars(dataA?.bars ?? null, dataB?.bars ?? null);
  const numbers = new Map<string, { key: string; label: string; a?: string; b?: string }>();
  for (const item of [...(dataA?.numbers ?? []), ...(dataB?.numbers ?? [])]) {
    if (!numbers.has(item.key)) numbers.set(item.key, { key: item.key, label: item.label });
  }
  for (const item of dataA?.numbers ?? []) numbers.get(item.key)!.a = item.display;
  for (const item of dataB?.numbers ?? []) numbers.get(item.key)!.b = item.display;

  return (
    <div className="border-t border-line bg-page/40 px-4 py-4">
      <div className="rounded-xl border border-line bg-surface p-4">
        <h4 className="mb-3 font-heading text-sm font-bold text-ink-900">{title}</h4>
        <div className="space-y-3.5">
          {rows.map(({ key, ...row }) => (
            <PairRow key={key} {...row} nameA={nameA} nameB={nameB} />
          ))}
        </div>
        {numbers.size > 0 ? (
          <dl className="mt-3 grid grid-cols-3 gap-2 border-t border-line pt-3 text-center">
            {[...numbers.values()].map((item) => (
              <div key={item.key}>
                <dt className="text-[11px] text-ink-500">{item.label}</dt>
                <dd className="num mt-0.5 text-sm font-bold">
                  <span style={{ color: COMPARE_PALETTE[0].ink }}>{item.a ?? "—"}</span>
                  <span className="mx-1 text-ink-500">/</span>
                  <span style={{ color: COMPARE_PALETTE[1].ink }}>{item.b ?? "—"}</span>
                </dd>
              </div>
            ))}
          </dl>
        ) : null}
      </div>
    </div>
  );
}

function BenchmarkCompare({ a, b }: { a: ProductDetail; b: ProductDetail }) {
  const geekbench = zipBars(geekbenchBars(a.slug, a.specs), geekbenchBars(b.slug, b.specs));
  const antutu = zipBars(antutuBars(a.slug, a.specs), antutuBars(b.slug, b.specs));
  if (geekbench.length === 0 && antutu.length === 0) return null;
  return (
    <div className="space-y-4 border-t border-line bg-page/40 px-4 py-4">
      <BarsCard title="Geekbench 6" rows={geekbench} nameA={a.name} nameB={b.name} />
      <BarsCard title="AnTuTu Benchmark 11" rows={antutu} nameA={a.name} nameB={b.name} />
    </div>
  );
}

export function SpecCompare({ a, b }: { a: ProductDetail; b: ProductDetail }) {
  const hasDxoMain = Boolean(dxomark(a.slug, a.specs) || dxomark(b.slug, b.specs));
  const hasDxoSelfie = Boolean(dxoSelfie(a.slug, a.specs) || dxoSelfie(b.slug, b.specs));
  return (
    <div className="space-y-6">
      <ScoresCompare a={a} b={b} />
      {SPEC_GROUPS.map((group) => {
        const sections = group.sections
          .map((section) => ({
            title: section.title,
            rows: section.fields
              .filter((field) => !PROGRESS_KEYS.has(field.key))
              .map((field) => ({
                field,
                values: [getRaw(a.specs, field.key), getRaw(b.specs, field.key)],
              }))
              .filter(({ values }) => values.some((value) => hasValue(value))),
          }))
          .filter((section) => section.rows.length > 0);

        const hasBenchmarks =
          group.key === "hardware" &&
          (geekbenchBars(a.slug, a.specs) || geekbenchBars(b.slug, b.specs));

        if (sections.length === 0 && !hasBenchmarks) return null;

        return (
          <section
            key={group.key}
            className="card scroll-mt-24 overflow-hidden"
            aria-labelledby={`cmp-${group.key}`}
          >
            <div className="section-head">
              <span className="section-icon">{GROUP_ICONS[group.key]}</span>
              <h2
                id={`cmp-${group.key}`}
                className="font-heading text-base font-bold text-ink-900"
              >
                {group.title}
              </h2>
            </div>

            {sections.length > 0 ? (
              <div className="overflow-x-auto">
                <table
                  className="w-full min-w-[560px] text-sm"
                  aria-label={`${group.title} — ${a.name} در برابر ${b.name}`}
                >
                  <caption className="sr-only">{group.title}</caption>
                  <tbody>
                    {sections.map((section, sectionIndex) => {
                      const isSelfie =
                        group.key === "camera" && section.title === "دوربین سلفی";
                      return (
                      <Fragment key={sectionIndex}>
                        {isSelfie && hasDxoMain ? (
                          <tr>
                            <td colSpan={3} className="p-0">
                              <DxoPair a={a} b={b} />
                            </td>
                          </tr>
                        ) : null}
                        {section.title ? (
                          <tr>
                            <th
                              colSpan={3}
                              scope="colgroup"
                              className="bg-page px-4 py-2 text-start text-xs font-bold text-brand-700"
                            >
                              {section.title}
                            </th>
                          </tr>
                        ) : null}
                        {section.rows.map(({ field, values }) => {
                          const winners = winnerIndices(field, values);
                          return (
                            <tr
                              key={field.key}
                              className="border-b border-line transition-colors last:border-0 hover:bg-page"
                            >
                              <th
                                scope="row"
                                className="w-40 px-4 py-2.5 text-start align-top font-medium text-ink-700"
                              >
                                {field.label}
                              </th>
                              {values.map((value, index) => {
                                const isWinner = winners.has(index);
                                const list = asList(value);
                                const palette = COMPARE_PALETTE[index];
                                return (
                                  <td
                                    key={index}
                                    className="px-4 py-2.5 text-center align-top"
                                    style={
                                      isWinner ? { backgroundColor: palette.soft } : undefined
                                    }
                                  >
                                    {list ? (
                                      <ul className="space-y-1 text-xs">
                                        {list.map((item) => (
                                          <li key={item} className="ltr">
                                            {item}
                                          </li>
                                        ))}
                                      </ul>
                                    ) : (
                                      <span
                                        className="ltr num inline-block"
                                        style={
                                          isWinner
                                            ? { color: palette.ink, fontWeight: 700 }
                                            : { color: "var(--ink-900)" }
                                        }
                                      >
                                        {formatValue(field, value)}
                                        {isWinner ? " ✓" : ""}
                                      </span>
                                    )}
                                  </td>
                                );
                              })}
                            </tr>
                          );
                        })}
                        {isSelfie && hasDxoSelfie ? (
                          <tr>
                            <td colSpan={3} className="p-0">
                              <DxoSelfiePair a={a} b={b} />
                            </td>
                          </tr>
                        ) : null}
                      </Fragment>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            ) : null}

            {group.key === "display" ? (
              <MetricPair a={a} b={b} getBar={(p) => brightnessBar(p.specs)} />
            ) : null}
            {group.key === "battery" ? (
              <MetricPair a={a} b={b} getBar={(p) => batteryLifeBar(p.specs)} />
            ) : null}
            {group.key === "sound" ? (
              <MetricPair a={a} b={b} getBar={(p) => loudnessBar(p.specs)} />
            ) : null}
            {group.key === "hardware" ? <BenchmarkCompare a={a} b={b} /> : null}
          </section>
        );
      })}
    </div>
  );
}
