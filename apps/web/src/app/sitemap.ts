import type { MetadataRoute } from "next";

import { getProducts } from "@/lib/api";
import { fullSlug } from "@/lib/product";
import { site } from "@/lib/site";

export default async function sitemap(): Promise<MetadataRoute.Sitemap> {
  const base = site.url.replace(/\/$/, "");
  const list = await getProducts({ category: "phone", status: "available", limit: 100 });
  const items = list?.items ?? [];

  const staticRoutes: MetadataRoute.Sitemap = [
    { url: `${base}/`, changeFrequency: "daily", priority: 1 },
    { url: `${base}/phones`, changeFrequency: "daily", priority: 0.9 },
    { url: `${base}/compare`, changeFrequency: "weekly", priority: 0.6 },
  ];

  const phoneRoutes: MetadataRoute.Sitemap = items.map((item) => ({
    url: `${base}/phone/${fullSlug(item)}`,
    changeFrequency: "weekly",
    priority: 0.8,
  }));

  const compareRoutes: MetadataRoute.Sitemap = [];
  for (let i = 0; i < items.length; i += 1) {
    for (let j = i + 1; j < items.length; j += 1) {
      compareRoutes.push({
        url: `${base}/phone-compare/${fullSlug(items[i])}-vs-${fullSlug(items[j])}`,
        changeFrequency: "weekly",
        priority: 0.5,
      });
    }
  }

  return [...staticRoutes, ...phoneRoutes, ...compareRoutes];
}
