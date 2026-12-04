export const site = {
  name: "موبوکال",
  latinName: "Mobocal",
  description:
    "مشخصات کامل و دقیق گوشی‌های هوشمند و مقایسه‌ی جزئیات فنی آن‌ها؛ نمایشگر، طراحی، سخت‌افزار، دوربین، باتری و اتصالات.",
  url: process.env.NEXT_PUBLIC_SITE_URL ?? "http://172.20.20.10:3000",
};

export const nav = [
  { href: "/phones", label: "گوشی‌ها" },
  { href: "/compare", label: "مقایسه" },
];

export const CATEGORY_LABEL = "گوشی";
