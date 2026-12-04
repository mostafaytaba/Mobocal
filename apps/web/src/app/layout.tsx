import type { Metadata, Viewport } from "next";
import localFont from "next/font/local";

import { Footer } from "@/components/footer";
import { Header } from "@/components/header";
import { site } from "@/lib/site";

import "./globals.css";

const dastkhat = localFont({
  src: "./fonts/Dastkhat-Variable.woff2",
  variable: "--font-dastkhat",
  weight: "100 900",
  display: "swap",
  fallback: ["system-ui", "Tahoma", "sans-serif"],
});

const dastkhatBar = localFont({
  src: "./fonts/DastkhatBar-Variable.woff2",
  variable: "--font-dastkhat-bar",
  weight: "100 900",
  display: "swap",
  fallback: ["system-ui", "Tahoma", "sans-serif"],
});

export const metadata: Metadata = {
  metadataBase: new URL(site.url),
  title: {
    default: `${site.name} — مشخصات و مقایسه‌ی گوشی‌ها`,
    template: `%s | ${site.name}`,
  },
  description: site.description,
  applicationName: site.name,
  keywords: ["مشخصات گوشی", "مقایسه گوشی", "نمایشگر", "دوربین", "باتری", "سخت‌افزار"],
  openGraph: {
    type: "website",
    locale: "fa_IR",
    siteName: site.name,
    title: `${site.name} — مشخصات و مقایسه‌ی گوشی‌ها`,
    description: site.description,
    url: site.url,
  },
  twitter: {
    card: "summary_large_image",
    title: `${site.name} — مشخصات و مقایسه‌ی گوشی‌ها`,
    description: site.description,
  },
  robots: { index: true, follow: true },
  alternates: { canonical: "/" },
};

export const viewport: Viewport = {
  themeColor: [
    { media: "(prefers-color-scheme: light)", color: "#f6f7fa" },
    { media: "(prefers-color-scheme: dark)", color: "#0b1220" },
  ],
  width: "device-width",
  initialScale: 1,
};

const themeScript = `
(function(){
  try {
    var stored = localStorage.getItem('mobocal-theme') || localStorage.getItem('mobokal-theme');
    var prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
    var theme = stored || (prefersDark ? 'dark' : 'light');
    document.documentElement.setAttribute('data-theme', theme);
  } catch (e) {}
})();
`;

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html
      lang="fa"
      dir="rtl"
      className={`${dastkhat.variable} ${dastkhatBar.variable}`}
      suppressHydrationWarning
    >
      <head>
        <script dangerouslySetInnerHTML={{ __html: themeScript }} />
      </head>
      <body className="flex min-h-dvh flex-col">
        <a
          href="#main"
          className="sr-only focus:not-sr-only focus:absolute focus:right-4 focus:top-4 focus:z-50 focus:rounded-md focus:bg-brand-600 focus:px-4 focus:py-2 focus:text-white"
        >
          رفتن به محتوای اصلی
        </a>
        <Header />
        <main id="main" className="flex-1">
          {children}
        </main>
        <Footer />
      </body>
    </html>
  );
}
