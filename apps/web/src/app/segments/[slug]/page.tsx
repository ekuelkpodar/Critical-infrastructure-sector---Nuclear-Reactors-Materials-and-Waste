import { redirect } from "next/navigation";
import { ContentDetailPage, detailMetadata } from "@/components/content";
import { SegmentStats } from "@/components/SegmentStats";

type P = { params: Promise<{ slug: string }> };
export async function generateMetadata({ params }: P) { return detailMetadata("segments", (await params).slug); }
const ORDER = ["what_it_is", "why_it_matters", "major_activities", "value_chain", "key_uses", "trends", "sustainability"];
const DEDICATED: Record<string, string> = { "nuclear-medicine": "/medicine", "industrial-applications": "/industrial", "scientific-research": "/science" };

export default async function Segment({ params }: P) {
  const { slug } = await params;
  if (DEDICATED[slug]) redirect(DEDICATED[slug]);
  return <ContentDetailPage table="segments" slug={slug} moduleHref={`/segments/${slug}`} order={ORDER} before={(d) => <SegmentStats codes={d.naics ?? []} />} />;
}
