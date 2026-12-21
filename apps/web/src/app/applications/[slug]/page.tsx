import { Callout, Card, DefinitionList } from "@atlas/ui";
import { ContentDetailPage, detailMetadata } from "@/components/content";

type P = { params: Promise<{ slug: string }> };
export async function generateMetadata({ params }: P) { return detailMetadata("applications", (await params).slug); }
export default async function Page({ params }: P) {
  const { slug } = await params;
  return <ContentDetailPage table="applications" slug={slug} moduleHref="/applications" notice={<Callout title="How it works, conceptually">Describes benefits and safety at an educational level. Clinical, licensing and operational decisions belong with qualified professionals and regulators.</Callout>} aside={(d) => <Card><h2 className="mb-2 text-sm font-semibold">Area</h2><DefinitionList items={[["Domain", ({ medicine: "Medicine", industry: "Industry", research: "Research", energy_space: "Energy and space" } as Record<string, string>)[d.domain] ?? d.domain ?? "—"]]} /></Card>} order={["what_it_is", "how_it_works", "radionuclides_or_sources", "benefits", "radiation_safety", "regulation", "scale_and_access"]} />;
}
