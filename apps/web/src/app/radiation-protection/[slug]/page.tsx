import { Callout } from "@atlas/ui";
import { ContentDetailPage, detailMetadata } from "@/components/content";

type P = { params: Promise<{ slug: string }> };
export async function generateMetadata({ params }: P) { return detailMetadata("guidance_topics", (await params).slug); }
export default async function Page({ params }: P) {
  const { slug } = await params;
  return <ContentDetailPage table="guidance_topics" slug={slug} moduleHref="/radiation-protection" notice={<Callout title="Educational summary">Figures are quoted from the cited regulators and scientific bodies with their context. Not medical or regulatory advice.</Callout>} />;
}
