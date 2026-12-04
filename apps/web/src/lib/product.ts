type Slugged = { slug: string; brand: { slug: string } };

/** اسلاگ کامل به سبک نانوریویو: brand-slug + product-slug */
export function fullSlug(product: Slugged): string {
  return `${product.brand.slug}-${product.slug}`;
}

/** اسلاگ جفت مقایسه: <a>-vs-<b> */
export function comparePairSlug(a: Slugged, b: Slugged): string {
  return `${fullSlug(a)}-vs-${fullSlug(b)}`;
}

export function phoneHref(product: Slugged): string {
  return `/phone/${fullSlug(product)}`;
}

export function compareHref(a: Slugged, b: Slugged): string {
  return `/phone-compare/${comparePairSlug(a, b)}`;
}
