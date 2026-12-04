import { Fragment } from "react";

import {
  BenchmarkCard,
  DxomarkWidget,
  ProgressBar,
  ScoresWidget,
} from "@/components/benchmark-bars";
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
} from "@/lib/benchmarks";
import { SPEC_GROUPS, asList, formatValue, getRaw } from "@/lib/specs";
import type { ProductDetail } from "@/lib/types";

function hasValue(value: unknown): boolean {
  if (value === undefined || value === null || value === "") return false;
  if (Array.isArray(value) && value.length === 0) return false;
  return true;
}

// These fields render as progress bars at the bottom of their section on the detail page.
const PROGRESS_KEYS = new Set([
  "display.brightness_nits",
  "battery.general",
  "sound.max_loudness",
]);

export function SpecDetail({ product }: { product: ProductDetail }) {
  const specs = product.specs;
  const slug = product.slug;

  const geekbench = geekbenchBars(slug, specs);
  const antutu = antutuBars(slug, specs);
  const dxo = dxomark(slug, specs);
  const dxoSelfieData = dxoSelfie(slug, specs);
  const brightness = brightnessBar(specs);
  const loudness = loudnessBar(specs);
  const batteryLife = batteryLifeBar(specs);
  const scores = scoreBars(specs);

  return (
    <div className="space-y-6">
      {scores ? <ScoresWidget bars={scores} /> : null}
      {SPEC_GROUPS.map((group) => {
        const sections = group.sections
          .map((section) => ({
            title: section.title,
            rows: section.fields
              .filter((field) => !PROGRESS_KEYS.has(field.key))
              .map((field) => ({ field, value: getRaw(specs, field.key) }))
              .filter(({ value }) => hasValue(value)),
          }))
          .filter((section) => section.rows.length > 0);

        const hasBenchmarks = group.key === "hardware" && (geekbench || antutu);
        if (sections.length === 0 && !hasBenchmarks) return null;

        return (
          <section
            key={group.key}
            id={`spec-${group.key}`}
            className="card scroll-mt-24 overflow-hidden"
            aria-labelledby={`spec-${group.key}-title`}
          >
            <div className="section-head">
              <span className="section-icon">{GROUP_ICONS[group.key]}</span>
              <h2
                id={`spec-${group.key}-title`}
                className="font-heading text-base font-bold text-ink-900"
              >
                {group.title}
              </h2>
            </div>

            {sections.length > 0 ? (
              <div className="divide-y divide-line">
                {sections.map((section, sectionIndex) => {
                  const isSelfie =
                    group.key === "camera" && section.title === "دوربین سلفی";
                  return (
                  <Fragment key={sectionIndex}>
                  {isSelfie && dxo ? (
                    <div className="bg-page/40 px-4 py-4">
                      <div className="rounded-xl border border-line bg-surface p-4">
                        <DxomarkWidget data={dxo} />
                      </div>
                    </div>
                  ) : null}
                  <div className="px-2 py-2">
                    {section.title ? (
                      <h3 className="mb-1 mt-2 px-3 font-heading text-sm font-bold text-brand-700">
                        {section.title}
                      </h3>
                    ) : null}
                    <dl className="divide-y divide-line">
                      {section.rows.map(({ field, value }) => {
                        const list = asList(value);
                        return (
                          <div
                            key={field.key}
                            className="grid grid-cols-1 gap-1 rounded-lg px-3 py-2.5 transition-colors hover:bg-page sm:grid-cols-[minmax(0,1fr)_minmax(0,1.35fr)] sm:items-start sm:gap-6"
                          >
                            <dt className="text-sm text-ink-500">{field.label}</dt>
                            <dd className="text-sm font-medium text-ink-900 sm:text-end">
                              {list ? (
                                <ul className="space-y-1 sm:inline-block sm:text-left">
                                  {list.map((item) => (
                                    <li key={item} className="ltr">
                                      {item}
                                    </li>
                                  ))}
                                </ul>
                              ) : (
                                <span className="ltr inline-block">
                                  {formatValue(field, value)}
                                </span>
                              )}
                            </dd>
                          </div>
                        );
                      })}
                    </dl>
                  </div>
                  {isSelfie && dxoSelfieData ? (
                    <div className="bg-page/40 px-4 py-4">
                      <div className="rounded-xl border border-line bg-surface p-4">
                        <DxomarkWidget
                          data={dxoSelfieData}
                          title="DxOMark — دوربین سلفی"
                        />
                      </div>
                    </div>
                  ) : null}
                  </Fragment>
                  );
                })}
              </div>
            ) : null}

            {group.key === "display" && brightness ? (
              <div className="border-t border-line bg-page/40 px-4 py-4">
                <ProgressBar {...brightness} />
              </div>
            ) : null}

            {group.key === "hardware" && (geekbench || antutu) ? (
              <div className="grid gap-3 border-t border-line bg-page/40 px-4 py-4 sm:grid-cols-2">
                {geekbench ? <BenchmarkCard title="Geekbench 6" bars={geekbench} /> : null}
                {antutu ? <BenchmarkCard title="AnTuTu Benchmark 11" bars={antutu} /> : null}
              </div>
            ) : null}

            {group.key === "battery" && batteryLife ? (
              <div className="border-t border-line bg-page/40 px-4 py-4">
                <ProgressBar {...batteryLife} />
              </div>
            ) : null}

            {group.key === "sound" && loudness ? (
              <div className="border-t border-line bg-page/40 px-4 py-4">
                <ProgressBar {...loudness} />
              </div>
            ) : null}

          </section>
        );
      })}
    </div>
  );
}

export { GROUP_ICONS };
