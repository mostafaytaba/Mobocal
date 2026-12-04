import Link from "next/link";

import { phoneHref } from "@/lib/product";
import type { ProductListItem } from "@/lib/types";

import { DeviceThumb } from "./device-thumb";

export function DeviceCard({ product }: { product: ProductListItem }) {
  const specs = product.specs;
  const chipset = specs?.hardware?.chipset as string | undefined;
  const displaySize = specs?.display?.size_in as number | undefined;
  const refresh = specs?.display?.refresh_hz as number | undefined;
  const battery = specs?.battery?.capacity_mah as number | undefined;

  return (
    <article className="card card-hover group relative flex flex-col overflow-hidden">
      <span
        aria-hidden
        className="absolute inset-x-0 top-0 h-1 bg-gradient-to-l from-brand-500 to-brand-700 opacity-70"
      />
      <Link href={phoneHref(product)} className="flex flex-1 flex-col p-4">
        <div className="relative mb-3 overflow-hidden rounded-lg bg-gradient-to-b from-brand-50 to-page">
          <DeviceThumb
            src={product.image_url}
            alt={product.name}
            sizes="(max-width: 640px) 45vw, 240px"
            className="aspect-square w-full bg-transparent"
          />
          {refresh ? (
            <span className="absolute end-2 top-2 rounded-pill bg-surface/90 px-2 py-0.5 text-[11px] font-bold text-brand-700 shadow-sm">
              {refresh} Hz
            </span>
          ) : null}
        </div>

        <div className="text-xs text-ink-500">{product.brand.name}</div>
        <h3 className="mt-1 line-clamp-2 font-heading text-base font-bold leading-6 text-ink-900 transition-colors group-hover:text-brand-600">
          {product.name}
        </h3>

        <dl className="mt-3 grid grid-cols-2 gap-2 text-xs text-ink-500">
          <div className="col-span-2">
            <dt className="sr-only">تراشه</dt>
            <dd className="ltr truncate text-ink-700">{chipset ?? "—"}</dd>
          </div>
          <div>
            <dt className="sr-only">نمایشگر</dt>
            <dd className="num">{displaySize ? `${displaySize} in` : "—"}</dd>
          </div>
          <div>
            <dt className="sr-only">باتری</dt>
            <dd className="num">{battery ? `${battery} mAh` : "—"}</dd>
          </div>
        </dl>
      </Link>

      <div className="mt-1 flex items-center justify-between border-t border-line px-4 py-3">
        <span className="text-xs font-medium text-ink-500">مشخصات فنی</span>
        <span className="inline-flex items-center gap-1 text-xs font-semibold text-brand-600 transition-transform group-hover:-translate-x-0.5">
          مشاهده
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" aria-hidden>
            <path
              d="M15 6l-6 6 6 6"
              stroke="currentColor"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>
        </span>
      </div>
    </article>
  );
}
