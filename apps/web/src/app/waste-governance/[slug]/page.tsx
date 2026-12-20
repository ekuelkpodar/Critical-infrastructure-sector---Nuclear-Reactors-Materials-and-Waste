import { Callout } from "@atlas/ui";
import { ContentDetailPage, detailMetadata } from "@/components/content";

type P = { params: Promise<{ slug: string }> };
export async function generateMetadata({ params }: P) { return detailMetadata("guidance_topics", (await params).slug); }
export default async function Page({ params }: P) {
  const { slug } = await params;
  return <ContentDetailPage table="guidance_topics" slug={slug} moduleHref="/waste-governance" notice={<Callout title="Policy summary">An educational summary of public policy and its history. Check the cited sources for the current legal and programme status.</Callout>} />;
}
