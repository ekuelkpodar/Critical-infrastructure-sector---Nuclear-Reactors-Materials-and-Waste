import Link from "next/link";
import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { Badge, Callout, Card, CardTitle, SourceList, formatPeriod, formatValue } from "@atlas/ui";
import { StateGenerationTable } from "@/components/tables";
import { BarChart, LineChart } from "@/components/charts";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { apiOrNull } from "@/lib/api";
import { sourceLine } from "@/lib/series";
import { RegionPicker } from "./RegionPicker";

export const metadata: Metadata = { title: "Electricity Generation", description: "Nuclear electricity in the United States and each state: annual net generation by energy source, the nuclear share, monthly generation and capacity, from the U.S. Energy Information Administration." };

type Pt = { period: string; value: number | null };
const pts = (s: Pt[]) => s.map((p) => [p.period, p.value] as [string, number | null]);
const last = (s: Pt[]) => [...s].reverse().find((p) => p.value != null);

export default async function Page({ searchParams }: { searchParams: Promise<{ region?: string }> }) {
  const region = (await searchParams).region ?? "US";
  const [g, us] = await Promise.all([apiOrNull<any>(`/generation?region=${encodeURIComponent(region)}`), region === "US" ? null : apiOrNull<any>("/generation")]);
  if (!g) notFound();
  const states = (us ?? g).states as any[];
  const options = [{ value: "US", label: "United States" }, ...[...states].sort((a, b) => a.name.localeCompare(b.name)).map((s) => ({ value: s.code, label: s.name }))];
  const mix = (g.mix as any[]).filter((m) => m.key !== "all");
  const years = Array.from(new Set(mix.flatMap((m) => m.series.map((p: Pt) => p.period)))).sort() as string[];
  const nuclear = mix.find((m) => m.key === "nuclear");
  const share = last(g.nuclear_share);
  const cap = last(g.capacity);
  const gen = nuclear ? last(nuclear.series) : undefined;
  const src = sourceLine(g.provenance.generation);
  const hasNuclear = !!nuclear && nuclear.series.some((p: Pt) => p.value != null);

  return (
    <div className="space-y-5">
      <PageHeader title={`Electricity Generation${region === "US" ? "" : ` · ${g.region.name}`}`} crumbs={crumbsFor("/generation")}
        description="How much electricity nuclear plants generate, how that compares with other sources, and how it changes month to month. All figures come from the U.S. Energy Information Administration (EIA)."
        badges={<><Badge tone="accent">EIA Open Data</Badge><Badge>{years[0]}–{years[years.length - 1]}</Badge></>} />
      <div className="flex flex-wrap items-end gap-3"><div className="w-64"><RegionPicker value={region} options={options} base="/generation" /></div>
        <p className="text-sm text-muted">Choose a state or select a bar in the state comparison below.</p></div>

      <div className="grid gap-3 sm:grid-cols-3">
        {[["Nuclear net generation", gen, "GWh"], ["Nuclear share of generation", share, "percent"], ["Nuclear net summer capacity", cap, "MW"]].map(([label, p, unit]: any) => (
          <Card key={label} as="div">
            <p className="text-xs font-medium text-muted">{label}</p>
            <p className="num mt-1 text-2xl font-semibold">{formatValue(p?.value ?? null, unit)}{p && unit !== "percent" ? <span className="ml-1 text-sm font-normal text-muted">{unit}</span> : null}</p>
            <p className="text-xs text-muted">{p ? `${formatPeriod(p.period)} · EIA` : "Not available — no nuclear generation or capacity reported for this region"}</p>
          </Card>
        ))}
      </div>

      {!hasNuclear && <Callout title="No nuclear generation reported">EIA reports no nuclear net generation for {g.region.name} in this period. The charts show the region's other sources; nuclear values are missing, not zero.</Callout>}

      <div className="grid gap-5 xl:grid-cols-2">
        <Card>
          <CardTitle sub="Annual net generation by energy source, GWh. Solar is utility-scale only.">Generation mix</CardTitle>
          <BarChart title={`Net generation by energy source, ${g.region.name}`} unit="GWh" stacked categories={years} height={340}
            series={mix.map((m, i) => ({ name: m.label, slot: i, data: years.map((y) => m.series.find((p: Pt) => p.period === y)?.value ?? null) }))} source={src} />
        </Card>
        <Card>
          <CardTitle sub="Nuclear net generation divided by net generation from all sources, percent">Nuclear share over time</CardTitle>
          <LineChart title={`Nuclear share of net generation, ${g.region.name}`} unit="percent" zeroBased series={[{ slot: 1, name: "Nuclear share", data: pts(g.nuclear_share) }]} source={src} />
        </Card>
        {g.monthly_nuclear.length > 0 && (
          <Card>
            <CardTitle sub="Monthly nuclear net generation, GWh. The most recent months are preliminary and revised by EIA.">Month by month</CardTitle>
            <LineChart title="Monthly nuclear net generation" unit="GWh" series={[{ slot: 0, name: "Nuclear", data: pts(g.monthly_nuclear) }]} source={src} />
          </Card>
        )}
        {g.capacity.length > 0 && (
          <Card>
            <CardTitle sub="Net summer capacity of nuclear generators, MW (EIA State Electricity Profiles)">Nuclear capacity</CardTitle>
            <LineChart title={`Nuclear net summer capacity, ${g.region.name}`} unit="MW" zeroBased series={[{ slot: 2, name: "Net summer capacity", data: pts(g.capacity) }]} source={sourceLine(g.provenance.capacity)} />
          </Card>
        )}
      </div>

      {states.length > 0 && (
        <Card>
          <CardTitle sub={`States with nuclear generation in ${(us ?? g).states_period}, ranked by nuclear share of in-state generation. Select a bar to open a state.`}>State comparison</CardTitle>
          <BarChart title={`Nuclear share of net generation by state, ${(us ?? g).states_period}`} unit="percent" horizontal labels
            categories={states.filter((s) => s.share != null).map((s) => s.name)} series={[{ name: "Nuclear share", data: states.filter((s) => s.share != null).map((s) => s.share) }]}
            links={states.filter((s) => s.share != null).map((s) => `/generation?region=${s.code}`)} source={src} />
          <div className="mt-4">
            <StateGenerationTable rows={states} />
          </div>
        </Card>
      )}

      <Callout title="Reading these numbers">{g.note} Net generation excludes electricity used by the plant itself. A state that generates a lot of nuclear electricity may export much of it to neighbouring states.</Callout>
      <Card><SourceList sources={g.sources} /><p className="mt-2 text-xs text-muted">Data: EIA Open Data API v2, electricity/electric-power-operational-data and state-electricity-profiles/capability. See <Link className="link" href="/data">Data and methodology</Link> for retrieval dates and limitations.</p></Card>
    </div>
  );
}
