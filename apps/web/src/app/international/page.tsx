import Link from "next/link";
import type { Metadata } from "next";
import { Badge, Callout, Card, CardTitle, SourceList } from "@atlas/ui";
import { ValueTable } from "@/components/tables";
import { BarChart, LineChart } from "@/components/charts";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { api } from "@/lib/api";
import { sourceLine } from "@/lib/series";

export const metadata: Metadata = { title: "International Comparison", description: "Nuclear electricity generation, share and capacity by country and for the world, the EU and the OECD, from Ember's yearly electricity data." };

const METRICS = [
  ["international-nuclear-share", "Share of electricity", "percent"],
  ["international-nuclear-generation", "Generation", "TWh"],
  ["international-nuclear-capacity", "Capacity", "GW"],
] as const;

export default async function Page({ searchParams }: { searchParams: Promise<{ metric?: string }> }) {
  const want = (await searchParams).metric;
  const metric = METRICS.find((m) => m[0] === want) ?? METRICS[0];
  const [d, world] = await Promise.all([api<any>(`/international?metric=${metric[0]}`), api<any>("/international?metric=international-nuclear-share")]);
  const rows = (d.countries as any[]).filter((c) => c.value != null);
  const unit = metric[2];
  return (
    <div className="space-y-5">
      <PageHeader title="International Comparison" crumbs={crumbsFor("/international")}
        description="How the United States compares with other countries that generate nuclear electricity, and how nuclear's share of world electricity has changed."
        badges={<><Badge tone="accent">Ember yearly electricity data</Badge><Badge>{d.periods[0]}–{d.periods[d.periods.length - 1]}</Badge></>} />
      <nav aria-label="Measure" className="flex flex-wrap gap-2">
        {METRICS.map(([slug, label]) => <Link key={slug} href={`/international?metric=${slug}`} aria-current={slug === metric[0] ? "page" : undefined}
          className={`rounded-full border px-3 py-1 text-sm ${slug === metric[0] ? "border-transparent bg-accent text-accent-fg" : "border-line bg-surface hover:border-accent"}`}>{label}</Link>)}
      </nav>
      <div className="grid gap-5 xl:grid-cols-2">
        <Card>
          <CardTitle sub={`${d.metric.name}, ${d.period}. Countries with nuclear generation in Ember's dataset.`}>By country</CardTitle>
          <BarChart title={`${d.metric.name} by country, ${d.period}`} unit={unit} horizontal labels categories={rows.map((c) => c.name)} series={[{ name: d.metric.name, data: rows.map((c) => c.value) }]} source={sourceLine(d.provenance)} />
        </Card>
        <div className="space-y-5">
          <Card>
            <CardTitle sub="Nuclear share of electricity generation, percent">World, EU and OECD</CardTitle>
            <LineChart title="Nuclear share of electricity: world, EU and OECD" unit="percent" zeroBased
              series={(world.history as any[]).map((h, i) => ({ slot: i, name: h.name, data: h.series.map((p: any) => [p.period, p.value]) }))} source={sourceLine(world.provenance)} />
          </Card>
          <Card>
            <CardTitle sub={`${d.metric.name}, United States (Ember's harmonised series)`}>United States</CardTitle>
            <LineChart title={`${d.metric.name}, United States (Ember)`} unit={unit} zeroBased series={[{ slot: 0, name: "United States", data: d.us_series.map((p: any) => [p.period, p.value]) }]} source={sourceLine(d.provenance)} />
            <p className="mt-2 text-xs text-muted">For U.S. analysis use EIA figures on the <Link className="link" href="/generation">Generation</Link> page; Ember harmonises national statistics, so values differ slightly.</p>
          </Card>
        </div>
      </div>
      <Card>
        <ValueTable caption={`${d.metric.name} by country and aggregate, ${d.period}`} rows={[...d.aggregates, ...d.countries]} labelHeader="Country or aggregate" valueHeader={`${d.metric.name} (${unit})`} unit={unit} />
      </Card>
      <Callout title="About this comparison">{d.note} Reactor-level data (for example from the IAEA Power Reactor Information System) is not stored by the Atlas.</Callout>
      <Card><SourceList sources={d.sources} /></Card>
    </div>
  );
}
