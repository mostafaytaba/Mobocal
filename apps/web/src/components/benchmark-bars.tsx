import type { BarSpec, DxomarkData } from "@/lib/benchmarks";
import { GROUP_ICONS } from "@/components/spec-icons";

export function ProgressBar({
  label,
  value,
  max,
  display,
  color,
}: BarSpec & { color?: string }) {
  const pct = max > 0 ? Math.max(2, Math.min(100, Math.round((value / max) * 100))) : 0;
  const fill = color
    ? `linear-gradient(90deg, ${color}, ${color})`
    : "var(--grad-brand)";
  const glow = color ? color : "var(--brand-500)";

  return (
    <div className="space-y-1.5">
      <div className="flex items-baseline justify-between gap-2">
        <span className="text-xs text-ink-500">{label}</span>
        <span className="num text-xs font-bold text-ink-900">{display}</span>
      </div>
      <div
        dir="ltr"
        className="h-2.5 w-full overflow-hidden rounded-pill ring-1 ring-inset ring-line/70"
        style={{ backgroundColor: "color-mix(in srgb, var(--ink-900) 7%, transparent)" }}
      >
        <div
          className="h-full rounded-pill"
          style={{
            width: `${pct}%`,
            backgroundImage: fill,
            boxShadow: `0 0 14px -3px ${glow}`,
          }}
          role="presentation"
        />
      </div>
    </div>
  );
}

export function BenchmarkCard({
  title,
  subtitle,
  bars,
  color,
}: {
  title: string;
  subtitle?: string;
  bars: BarSpec[];
  color?: string;
}) {
  return (
    <div className="rounded-xl border border-line bg-surface p-4">
      <div className="mb-3 flex items-center justify-between gap-2">
        <h4 className="font-heading text-sm font-bold text-ink-900">{title}</h4>
        {subtitle ? (
          <span className="text-[11px] font-medium text-ink-500">{subtitle}</span>
        ) : null}
      </div>
      <div className="space-y-3">
        {bars.map(({ key, ...bar }) => (
          <ProgressBar key={key} {...bar} color={color} />
        ))}
      </div>
    </div>
  );
}

export function ScoresWidget({ bars, color }: { bars: BarSpec[]; color?: string }) {
  const overall = bars.find((bar) => bar.key === "overall");
  const rest = bars.filter((bar) => bar.key !== "overall");

  return (
    <section className="card overflow-hidden" aria-labelledby="scores-title">
      <div className="section-head">
        <span className="section-icon">{GROUP_ICONS.scores}</span>
        <h2 id="scores-title" className="font-heading text-base font-bold text-ink-900">
          امتیاز موبوکال
        </h2>
      </div>
      <div className="grid gap-x-6 gap-y-4 px-4 py-4 sm:grid-cols-2">
        {rest.map(({ key, ...bar }) => (
          <ProgressBar key={key} {...bar} color={color} />
        ))}
      </div>
      {overall ? (
        <div className="border-t border-line bg-page/40 px-4 py-4">
          <div className="mb-2 flex items-end justify-between gap-3">
            <span className="font-heading text-sm font-bold text-ink-900">
              {overall.label}
            </span>
            <span className="num text-2xl font-extrabold text-gradient">
              {overall.display}
            </span>
          </div>
          <ProgressBar {...overall} color={color} />
        </div>
      ) : null}
    </section>
  );
}

export function DxomarkWidget({
  data,
  color,
  title = "DxOMark",
}: {
  data: DxomarkData;
  color?: string;
  title?: string;
}) {
  return (
    <div>
      <h4 className="mb-3 font-heading text-sm font-bold text-ink-900">{title}</h4>
      <div className="space-y-3">
        {data.bars.map(({ key, ...bar }) => (
          <ProgressBar key={key} {...bar} color={color} />
        ))}
      </div>
      <dl className="mt-3 grid grid-cols-3 gap-2 border-t border-line pt-3">
        {data.numbers.map((item) => (
          <div key={item.key} className="text-center">
            <dt className="text-[11px] text-ink-500">{item.label}</dt>
            <dd className="num mt-0.5 text-sm font-bold text-ink-900">{item.display}</dd>
          </div>
        ))}
      </dl>
    </div>
  );
}
