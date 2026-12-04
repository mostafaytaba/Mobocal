"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";

export function SearchBox({ autoFocus = false }: { autoFocus?: boolean }) {
  const router = useRouter();
  const [query, setQuery] = useState("");

  function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const value = query.trim();
    if (value.length > 0) {
      router.push(`/search?q=${encodeURIComponent(value)}`);
    }
  }

  return (
    <form role="search" onSubmit={submit} className="relative w-full md:w-72">
      <label htmlFor="site-search" className="sr-only">
        جستجوی دستگاه
      </label>
      <svg
        width="16"
        height="16"
        viewBox="0 0 24 24"
        fill="none"
        aria-hidden
        className="pointer-events-none absolute right-3 top-1/2 -translate-y-1/2 text-ink-300"
      >
        <circle cx="11" cy="11" r="7" stroke="currentColor" strokeWidth="1.8" />
        <path d="m16.5 16.5 4 4" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" />
      </svg>
      <input
        id="site-search"
        type="search"
        name="q"
        value={query}
        autoFocus={autoFocus}
        onChange={(event) => setQuery(event.target.value)}
        placeholder="جستجوی گوشی…"
        className="h-10 w-full rounded-md border border-line bg-surface pr-9 pl-3 text-sm
                   text-ink-900 placeholder:text-ink-300 focus:border-brand-500 focus:outline-none"
      />
    </form>
  );
}
