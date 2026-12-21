import { Callout, Card, CardTitle, DefinitionList } from "@atlas/ui";
import { LineChart } from "@/components/charts";
import { ContentDetailPage, detailMetadata } from "@/components/content";
import { apiOrNull } from "@/lib/api";

type P = { params: Promise<{ slug: string }> };
export async function generateMetadata({ params }: P) { return detailMetadata("radionuclides", (await params).slug); }

export default async function Page({ params }: P) {
  const { slug } = await params;
  const decay = await apiOrNull<any>(`/isotopes/${slug}/decay?points=61`);
  // Fixed decimals keep the category axis in numeric order.
  const maxT = decay?.points?.length ? decay.points[decay.points.length - 1].t : 0;
  const dec = maxT >= 100 ? 0 : maxT >= 10 ? 1 : 2;
  return <ContentDetailPage table="radionuclides" slug={slug} moduleHref="/isotopes"
    notice={<Callout title="Reference data">Physical properties from evaluated nuclear data. Uses are described at an educational level; the Atlas holds no information about where material is held.</Callout>}
    before={() => decay?.available ? (
      <Card>
        <CardTitle sub={`Share of the original amount remaining over six half-lives. Half-life ${decay.half_life}. Daughter products are not shown.`}>Decay curve</CardTitle>
        <LineChart title={`Radioactive decay of ${decay.symbol ?? decay.name}`} unit="share remaining" xName={`Time (${decay.time_unit})`} zeroBased
          series={[{ slot: 0, name: "Fraction remaining", data: decay.points.map((p: any) => [Number(p.t).toLocaleString("en-US", { minimumFractionDigits: dec, maximumFractionDigits: dec, useGrouping: false }), p.fraction]) }]} source="Computed from the recorded half-life: N(t) = N0 · 2^(−t/T½)" />
        <p className="mt-2 text-xs text-muted">{decay.method}</p>
      </Card>
    ) : null}
    aside={(d) => <Card><h2 className="mb-2 text-sm font-semibold">Properties</h2><DefinitionList items={[["Symbol", d.symbol ?? "—"], ["Element", d.element ?? "—"], ["Mass number", d.mass_number ?? "—"], ["Half-life", d.half_life ?? "—"], ["Decay modes", (d.decay_modes ?? []).join(", ") || "—"], ["How it is obtained", ORIGIN[d.origin] ?? d.origin ?? "—"]]} /></Card>} />;
}

const ORIGIN: Record<string, string> = {
  accelerator: "Produced in a particle accelerator or cyclotron",
  decay_product: "Obtained from the decay of a parent radionuclide (often in a generator)",
  fission_product: "Formed by nuclear fission",
  natural: "Occurs naturally",
  reactor: "Produced by neutron irradiation in a reactor",
};
