export type BrandBrief = {
  id: number;
  slug: string;
  name: string;
  logo_url: string | null;
};

export type CategoryBrief = {
  id: number;
  slug: string;
  name_fa: string;
  name_en: string;
};

export type ChipBrief = {
  id: number;
  slug: string;
  name: string;
  type: string;
};

export type Variant = {
  ram_gb: number | null;
  storage_gb: number | null;
  model_code: string | null;
  region: string | null;
};

// Specs shape modeled after NanoReview; values are mostly English and free-form.
export type Specs = Record<string, any>;

export type ProductListItem = {
  id: number;
  slug: string;
  name: string;
  brand: BrandBrief;
  category: CategoryBrief;
  chip: ChipBrief | null;
  release_date: string | null;
  status: string;
  image_url: string | null;
  completeness: number;
  score: number | null;
  specs: Specs;
};

export type ProductDetail = ProductListItem & {
  data_status: string;
  canonical_key: string;
  variants: Variant[];
  updated_at: string | null;
};

export type ProductListOut = {
  items: ProductListItem[];
  next_cursor: string | null;
  has_more: boolean;
};

export type BenchmarkRow = {
  test_slug: string;
  test_name: string;
  source_slug: string;
  source_name: string;
  unit: string | null;
  higher_is_better: boolean;
  score_bucket: string;
  version: string | null;
  value: number;
  source_url: string | null;
  measured_at: string | null;
};

export type ProductBenchmarksOut = {
  product: ProductListItem;
  results: BenchmarkRow[];
};

export type TestOut = {
  id: number;
  slug: string;
  name: string;
  unit: string | null;
  higher_is_better: boolean;
  target_type: string;
  score_bucket: string;
  source_slug: string;
  source_name: string;
};

export type RankingItem = {
  rank: number;
  value: number;
  version: string | null;
  product: ProductListItem;
};

export type RankingOut = {
  test: TestOut;
  category: string | null;
  items: RankingItem[];
};

export type CompareCell = {
  product_id: number;
  value: number | null;
  normalized: number | null;
  is_winner: boolean;
  version: string | null;
};

export type CompareRow = {
  test_slug: string;
  test_name: string;
  source_slug: string;
  source_name: string;
  unit: string | null;
  higher_is_better: boolean;
  score_bucket: string;
  best_value: number | null;
  cells: CompareCell[];
};

export type ComparedProduct = {
  product: ProductListItem;
  overall_score: number | null;
  stored_score: number | null;
  buckets: Record<string, number>;
};

export type CompareOut = {
  products: ComparedProduct[];
  rows: CompareRow[];
  weights: Record<string, number>;
  cached: boolean;
};

export type ChipDetail = {
  id: number;
  slug: string;
  name: string;
  type: string;
  brand: BrandBrief | null;
  specs: Record<string, unknown>;
  products: ProductListItem[];
};

export type SearchOut = {
  query: string;
  items: ProductListItem[];
};
