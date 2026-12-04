import { BUCKET_LABELS, formatNumber, unitLabel } from "@/lib/format";
import type { BenchmarkRow } from "@/lib/types";

import { VersionBadge } from "./badge";

const BUCKET_ORDER = ["performance", "camera", "battery", "display", "other"];

function groupByBucket(results: BenchmarkRow[]): Array<[string, BenchmarkRow[]]> {
  const map = new Map<string, BenchmarkRow[]>();
  for (const row of results) {
    const list = map.get(row.score_bucket) ?? [];
    list.push(row);
    map.set(row.score_bucket, list);
  }
  return BUCKET_ORDER.filter((bucket) => map.has(bucket)).map(
    (bucket) => [bucket, map.get(bucket) as BenchmarkRow[]] as [string, BenchmarkRow[]],
  );
}

export function BenchmarkTable({ results }: { results: BenchmarkRow[] }) {
  if (results.length === 0) {
    return (
      <p className="rounded-md border border-dashed border-line px-4 py-6 text-center text-sm text-ink-500">
        هنوز نتیجهٔ بنچمارکی برای این دستگاه ثبت نشده است.
      </p>
    );
  }

  return (
    <div className="space-y-6">
      {groupByBucket(results).map(([bucket, rows]) => (
        <section key={bucket} aria-labelledby={`bucket-${bucket}`}>
          <h3 id={`bucket-${bucket}`} className="mb-2 font-heading text-base font-bold text-ink-900">
            {BUCKET_LABELS[bucket] ?? bucket}
          </h3>
          <div className="card overflow-hidden">
            <table className="w-full text-sm">
              <caption className="sr-only">{`نتیجهٔ بنچمارک‌های ${BUCKET_LABELS[bucket] ?? bucket}`}</caption>
              <thead>
                <tr className="border-b border-line bg-surface-raised text-xs text-ink-500">
                  <th scope="col" className="px-4 py-2.5 text-right font-medium">
                    تست
                  </th>
                  <th scope="col" className="px-4 py-2.5 text-right font-medium">
                    منبع
                  </th>
                  <th scope="col" className="px-4 py-2.5 text-left font-medium">
                    امتیاز
                  </th>
                </tr>
              </thead>
              <tbody>
                {rows.map((row) => (
                  <tr key={`${row.test_slug}-${row.version ?? ""}`} className="border-b border-line last:border-0">
                    <th scope="row" className="px-4 py-3 text-right font-medium text-ink-900">
                      <span className="ltr inline-block">{row.test_name}</span>
                    </th>
                    <td className="px-4 py-3">
                      <span className="flex flex-wrap items-center gap-2 text-xs text-ink-500">
                        <span className="ltr">{row.source_name}</span>
                        <VersionBadge version={row.version} />
                      </span>
                    </td>
                    <td className="px-4 py-3 text-left">
                      <span className="num font-heading text-base font-bold text-ink-900">
                        {formatNumber(row.value)}
                      </span>
                      {row.unit ? (
                        <span className="ms-1 text-xs text-ink-500">{unitLabel(row.unit)}</span>
                      ) : null}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      ))}
    </div>
  );
}
