import { Callout, Card, DefinitionList } from "@atlas/ui";
import { ContentDetailPage, detailMetadata } from "@/components/content";

type P = { params: Promise<{ slug: string }> };
export async function generateMetadata({ params }: P) { return detailMetadata("waste_classes", (await params).slug); }
export default async function Page({ params }: P) {
  const { slug } = await params;
  return <ContentDetailPage table="waste_classes" slug={slug} moduleHref="/waste" aside={(d) => <Card><h2 className="mb-2 text-sm font-semibold">Classification</h2><DefinitionList items={[["Scheme", d.jurisdiction ?? "—"], ["Basis", d.classification_basis ?? "—"]]} /></Card>} order={["what_it_is", "origin", "characteristics", "management_pathway", "disposal_options", "regulatory_framework", "current_status"]} />;
}
