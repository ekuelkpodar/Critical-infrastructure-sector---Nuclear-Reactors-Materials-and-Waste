import { Callout, Card, DefinitionList } from "@atlas/ui";
import { ContentDetailPage, detailMetadata } from "@/components/content";

type P = { params: Promise<{ slug: string }> };
export async function generateMetadata({ params }: P) { return detailMetadata("safety_controls", (await params).slug); }
export default async function Page({ params }: P) {
  const { slug } = await params;
  return <ContentDetailPage table="safety_controls" slug={slug} moduleHref="/safety" notice={<Callout title="A general principle">An educational explanation of a safety concept as described in public IAEA and NRC material. It describes no specific plant.</Callout>} />;
}
