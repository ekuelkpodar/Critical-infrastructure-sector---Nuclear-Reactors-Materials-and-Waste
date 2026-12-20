import { Callout } from "@atlas/ui";
import { ContentDetailPage, detailMetadata } from "@/components/content";

type P = { params: Promise<{ slug: string }> };
export async function generateMetadata({ params }: P) { return detailMetadata("guidance_topics", (await params).slug); }
export default async function Page({ params }: P) {
  const { slug } = await params;
  return <ContentDetailPage table="guidance_topics" slug={slug} moduleHref="/environment" notice={<Callout title="Educational summary">Summarises public sources at a national or conceptual level. Site-specific monitoring data are not included.</Callout>} />;
}
