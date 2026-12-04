import type {
  BrandBrief,
  ChipDetail,
  CompareOut,
  ProductBenchmarksOut,
  ProductDetail,
  ProductListOut,
  RankingOut,
  SearchOut,
  TestOut,
} from "./types";

const API_BASE = process.env.API_URL ?? "http://api:8000";
const V1 = `${API_BASE}/api/v1`;

export const REVALIDATE = 300;

async function getJson<T>(path: string, revalidate: number = REVALIDATE): Promise<T | null> {
  try {
    const response = await fetch(`${V1}${path}`, {
      headers: { accept: "application/json" },
      next: { revalidate },
    });
    if (!response.ok) return null;
    return (await response.json()) as T;
  } catch {
    return null;
  }
}

export type ProductQuery = {
  category?: string;
  brand?: string;
  q?: string;
  chip?: string;
  year?: number;
  status?: string;
  min_ram?: number;
  min_battery?: number;
  sort?: string;
  cursor?: string;
  limit?: number;
};

export function getProducts(query: ProductQuery = {}): Promise<ProductListOut | null> {
  const params = new URLSearchParams();
  for (const [key, value] of Object.entries(query)) {
    if (value !== undefined && value !== null && value !== "") {
      params.set(key, String(value));
    }
  }
  const qs = params.toString();
  return getJson<ProductListOut>(`/products${qs ? `?${qs}` : ""}`);
}

export function getProduct(slug: string): Promise<ProductDetail | null> {
  return getJson<ProductDetail>(`/products/${encodeURIComponent(slug)}`);
}

export function getProductBenchmarks(slug: string): Promise<ProductBenchmarksOut | null> {
  return getJson<ProductBenchmarksOut>(`/products/${encodeURIComponent(slug)}/benchmarks`);
}

export function getCompare(ids: number[]): Promise<CompareOut | null> {
  return getJson<CompareOut>(`/compare?ids=${ids.join(",")}`);
}

export function getRankings(
  testSlug: string,
  category = "phone",
  limit = 50,
): Promise<RankingOut | null> {
  return getJson<RankingOut>(
    `/rankings/${encodeURIComponent(testSlug)}?category=${category}&limit=${limit}`,
  );
}

export function getChip(slug: string): Promise<ChipDetail | null> {
  return getJson<ChipDetail>(`/chips/${encodeURIComponent(slug)}`);
}

export function searchProducts(q: string, limit = 20): Promise<SearchOut | null> {
  return getJson<SearchOut>(`/search?q=${encodeURIComponent(q)}&limit=${limit}`, 60);
}

export function getTests(): Promise<TestOut[] | null> {
  return getJson<TestOut[]>("/tests");
}

export function getBrands(): Promise<BrandBrief[] | null> {
  return getJson<BrandBrief[]>("/brands", 3600);
}
