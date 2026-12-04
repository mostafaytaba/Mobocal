import Link from "next/link";

import { site } from "@/lib/site";

export function Footer() {
  return (
    <footer className="mt-16 border-t border-line bg-surface">
      <div className="container-page grid gap-8 py-10 md:grid-cols-3">
        <div>
          <div className="flex items-center gap-3">
            <span className="brand-mark h-12 w-12 text-brand-600" aria-hidden />
            <span className="text-gradient font-heading text-2xl font-bold">{site.name}</span>
          </div>
          <p className="mt-3 max-w-sm text-sm leading-6 text-ink-500">{site.description}</p>
        </div>

        <nav aria-label="لینک‌های سایت" className="text-sm">
          <h2 className="mb-3 font-heading text-sm font-bold text-ink-900">بخش‌ها</h2>
          <ul className="space-y-2 text-ink-500">
            <li>
              <Link href="/phones" className="hover:text-brand-600">
                فهرست گوشی‌ها
              </Link>
            </li>
            <li>
              <Link href="/compare" className="hover:text-brand-600">
                مقایسهٔ گوشی‌ها
              </Link>
            </li>
            <li>
              <Link href="/phone/samsung-galaxy-s24-ultra" className="hover:text-brand-600">
                سامسونگ گلکسی S24 Ultra
              </Link>
            </li>
            <li>
              <Link href="/phone/samsung-galaxy-s23-ultra" className="hover:text-brand-600">
                سامسونگ گلکسی S23 Ultra
              </Link>
            </li>
          </ul>
        </nav>

        <div className="text-sm">
          <h2 className="mb-3 font-heading text-sm font-bold text-ink-900">دربارهٔ داده‌ها</h2>
          <p className="leading-6 text-ink-500">
            مشخصات فنی هر گوشی در دسته‌های نمایشگر، طراحی، سخت‌افزار، حافظه، نرم‌افزار، باتری، دوربین،
            شبکه و صدا نمایش داده می‌شود. مقادیر و واحدها به‌صورت استاندارد و انگلیسی هستند.
          </p>
        </div>
      </div>

      <div className="border-t border-line">
        <div className="container-page flex flex-col items-center justify-between gap-2 py-4 text-xs text-ink-500 sm:flex-row">
          <span>© {site.name}</span>
          <span className="ltr">{site.latinName}</span>
        </div>
      </div>
    </footer>
  );
}
