import { redirect } from "next/navigation";

import { getProduct } from "@/lib/api";
import { fullSlug } from "@/lib/product";

type Params = Promise<{ slug: string }>;

// Legacy route; redirects to the new NanoReview-style path.
export default async function LegacyPhonePage({ params }: { params: Params }) {
  const { slug } = await params;
  const product = await getProduct(slug);
  if (!product) redirect("/phones");
  redirect(`/phone/${fullSlug(product)}`);
}
