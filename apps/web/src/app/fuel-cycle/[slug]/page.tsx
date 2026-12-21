import { Callout, Card, DefinitionList } from "@atlas/ui";
import { ContentDetailPage, detailMetadata } from "@/components/content";

type P = { params: Promise<{ slug: string }> };
export async function generateMetadata({ params }: P) { return detailMetadata("fuel_cycle_stages", (await params).slug); }
export default async function Page({ params }: P) {
  const { slug } = await params;
  return <ContentDetailPage table="fuel_cycle_stages" slug={slug} moduleHref="/fuel-cycle" notice={<Callout title="A fuel cycle stage">Explained at a conceptual and policy level. No process parameters, material quantities or facility information are included.</Callout>} />;
}
