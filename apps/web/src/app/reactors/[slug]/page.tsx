import { Callout, Card, DefinitionList } from "@atlas/ui";
import { ContentDetailPage, detailMetadata } from "@/components/content";

type P = { params: Promise<{ slug: string }> };
export async function generateMetadata({ params }: P) { return detailMetadata("reactor_designs", (await params).slug); }
export default async function Page({ params }: P) {
  const { slug } = await params;
  return <ContentDetailPage table="reactor_designs" slug={slug} moduleHref="/reactors" notice={<Callout title="A reactor family">A conceptual description of a reactor type. It does not describe any specific plant, and status information reflects public sources on the verification date.</Callout>} aside={(d) => <Card><h2 className="mb-2 text-sm font-semibold">At a glance</h2><DefinitionList items={[["Generation", d.generation ?? "—"], ["Coolant", d.coolant ?? "—"], ["Moderator", d.moderator ?? "—"], ["Fuel", d.fuel ?? "—"], ["Deployment status", d.deployment_status ?? "—"]]} /></Card>} />;
}
