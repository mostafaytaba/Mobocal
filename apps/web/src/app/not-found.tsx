import Link from "next/link";

export default function NotFound() {
  return (
    <div className="container-page flex flex-col items-center justify-center py-24 text-center">
      <p className="num font-heading text-5xl font-bold text-brand-600">۴۰۴</p>
      <h1 className="mt-4 font-heading text-2xl font-bold text-ink-900">صفحه پیدا نشد</h1>
      <p className="mt-2 max-w-md text-sm leading-6 text-ink-500">
        آدرسی که باز کرده‌اید وجود ندارد یا حذف شده است. می‌توانید از فهرست گوشی‌ها ادامه دهید.
      </p>
      <div className="mt-6 flex flex-wrap justify-center gap-3">
        <Link href="/phones" className="btn-primary">
          فهرست گوشی‌ها
        </Link>
        <Link href="/" className="btn-secondary">
          صفحهٔ اصلی
        </Link>
      </div>
    </div>
  );
}
