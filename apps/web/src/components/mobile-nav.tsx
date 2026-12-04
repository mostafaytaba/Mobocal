"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { createPortal } from "react-dom";

import { nav, site } from "@/lib/site";

import { SearchBox } from "./search-box";
import { ThemeToggle } from "./theme-toggle";

export function MobileNav() {
  const [open, setOpen] = useState(false);
  const [mounted, setMounted] = useState(false);

  useEffect(() => setMounted(true), []);

  useEffect(() => {
    if (!open) return;
    const original = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    function onKey(event: KeyboardEvent) {
      if (event.key === "Escape") setOpen(false);
    }
    window.addEventListener("keydown", onKey);
    return () => {
      document.body.style.overflow = original;
      window.removeEventListener("keydown", onKey);
    };
  }, [open]);

  return (
    <>
      <button
        type="button"
        onClick={() => setOpen(true)}
        className="btn-secondary !h-10 !w-10 !px-0 md:hidden"
        aria-label="باز کردن منو"
        aria-expanded={open}
        aria-controls="mobile-drawer"
      >
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" aria-hidden>
          <path
            d="M4 7h16M4 12h16M4 17h16"
            stroke="currentColor"
            strokeWidth="1.9"
            strokeLinecap="round"
          />
        </svg>
      </button>

      {mounted
        ? createPortal(
            <div
              className={`fixed inset-0 z-50 md:hidden ${open ? "" : "pointer-events-none"}`}
              aria-hidden={!open}
            >
              <div
                className={`absolute inset-0 bg-ink-900/40 backdrop-blur-sm transition-opacity duration-200 ${
                  open ? "opacity-100" : "opacity-0"
                }`}
                onClick={() => setOpen(false)}
              />
              <aside
                id="mobile-drawer"
                role="dialog"
                aria-modal="true"
                aria-label="منوی موبایل"
                style={{ backgroundColor: "var(--surface)" }}
                className={`absolute inset-y-0 left-0 flex w-72 max-w-[85%] flex-col border-r border-line shadow-lg transition-transform duration-300 ease-standard ${
                  open ? "translate-x-0" : "-translate-x-full"
                }`}
              >
                <div className="flex items-center justify-between border-b border-line px-4 py-3">
                  <Link
                    href="/"
                    onClick={() => setOpen(false)}
                    className="flex items-center gap-2"
                    aria-label={site.name}
                  >
                    <span className="brand-mark h-9 w-9 text-brand-600" aria-hidden />
                    <span className="font-heading text-lg font-bold text-ink-900">
                      {site.name}
                    </span>
                  </Link>
                  <button
                    type="button"
                    onClick={() => setOpen(false)}
                    className="btn-ghost !h-9 !w-9 !px-0"
                    aria-label="بستن منو"
                  >
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" aria-hidden>
                      <path
                        d="M6 6l12 12M18 6L6 18"
                        stroke="currentColor"
                        strokeWidth="1.9"
                        strokeLinecap="round"
                      />
                    </svg>
                  </button>
                </div>

                <div className="px-4 py-3">
                  <SearchBox />
                </div>

                <nav aria-label="ناوبری موبایل" className="flex flex-col gap-1 px-2">
                  {nav.map((item) => (
                    <Link
                      key={item.href}
                      href={item.href}
                      onClick={() => setOpen(false)}
                      className="rounded-lg px-3 py-2.5 text-sm font-medium text-ink-700 transition-colors hover:bg-brand-50 hover:text-brand-700"
                    >
                      {item.label}
                    </Link>
                  ))}
                </nav>

                <div className="mt-auto flex items-center justify-between border-t border-line px-4 py-3">
                  <span className="text-xs text-ink-500">حالت نمایش</span>
                  <ThemeToggle />
                </div>
              </aside>
            </div>,
            document.body,
          )
        : null}
    </>
  );
}
