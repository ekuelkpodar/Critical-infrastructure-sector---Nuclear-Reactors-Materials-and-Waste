import Link from "next/link";
import type { Metadata } from "next";
import type { Kpi } from "@atlas/types";
import { Badge, Callout, Card, CardTitle, NotAvailableCard, SourceList, StatCard, formatValue } from "@atlas/ui";
import { BarChart, LineChart } from "@/components/charts";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { Tour } from "@/components/Tour";
import { api, apiOrNull } from "@/lib/api";
import { sourceLine } from "@/lib/series";

export const metadata: Metadata = { title: "National Overview", description: "Executive dashboard for the U.S. Nuclear Reactors, Materials, and Waste Sector: nuclear electricity, fleet availability, workforce and international context, each figure with its source." };

const GROUPS = ["Electricity", "Fleet", "Workforce", "International"];
type Pt = { period: string; value: number | null };
const pts = (s: Pt[]) => s.map((p) => [p.period, p.value] as [string, number | null]);

export default async function Overview() {
  const [o, gen, fleet, intl] = await Promise.all([
    api<{ sector: any; kpis: Kpi[]; not_available: { label: string; reason: string }[]; coverage: any; datasets: any[] }>("/overview"),
    apiOrNull<any>("/generation"),
    apiOrNull<any>("/fleet"),
    apiOrNull<any>("/international"),
  ]);
  const nuclear = gen?.mix.find((m: any) => m.key === "nuclear");
  const states = (gen?.states ?? []).filter((s: any) => s.share != null).slice(0, 15);
  const top = (intl?.countries ?? []).filter((c: any) => c.value != null).slice(0, 15);
  const recentMonthly = (gen?.monthly_nuclear ?? []).slice(-60);
  const outage = (fleet?.series["fleet-outage-percent"] ?? []).slice(-72);

  return (
    <div className="space-y-6">
      <PageHeader title="National Overview" crumbs={crumbsFor("/overview")}
        description={<>The U.S. Nuclear Reactors, Materials, and Waste Sector at a glance. Every figure is a dated observation from a named public source; open <em>Definition and source</em> on any card to see how it was measured and what it does not cover.</>}
        badges={<><Badge tone="accent">Public statistics</Badge><Badge>{o.coverage.observations.toLocaleString()} observations · {o.coverage.first_year}–{o.coverage.last_year}</Badge><Badge>{o.coverage.datasets_loaded} of {o.coverage.datasets_registered} datasets loaded</Badge></>} />
      <Tour />

      <Card id="tour-sector">
        <div className="grid gap-4 lg:grid-cols-[1fr_auto]">
          <div>
            <h2 className="text-base font-semibold">What is the Nuclear Reactors, Materials, and Waste Sector?</h2>
            <p className="mt-1 max-w-[80ch] text-[0.95rem]">{o.sector.description}</p>
            <p className="mt-2 text-sm text-muted">Critical infrastructure sector {o.sector.number} of 16 · Sector Risk Management Agency: {o.sector.srma}. The U.S. Nuclear Regulatory Commission is the primary safety and security regulator for civilian nuclear activities.</p>
          </div>
          <dl className="grid grid-cols-3 gap-4 self-start text-center lg:w-96">
            {[[o.coverage.reactor_designs, "reactor designs explained"], [o.coverage.radionuclides, "radionuclides profiled"], [o.coverage.regulations, "laws, rules and standards"]].map(([v, l]) => (
              <div key={l as string} className="rounded-md bg-surface-2 px-2 py-3"><dd className="num text-xl font-semibold">{v}</dd><dt className="text-xs text-muted">{l}</dt></div>
            ))}
          </dl>
        </div>
      </Card>

      {GROUPS.map((g) => {
        const ks = o.kpis.filter((k) => k.group === g);
        if (!ks.length) return null;
        return (
          <section key={g} aria-labelledby={`g-${g}`} id={g === "Electricity" ? "tour-kpis" : undefined}>
            <h2 id={`g-${g}`} className="mb-2 text-lg font-semibold">{g}</h2>
            <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">{ks.map((k) => <StatCard key={k.id} kpi={k} />)}</div>
          </section>
        );
      })}

      <div className="grid gap-5 xl:grid-cols-2" id="tour-charts">
        {nuclear && (
          <Card>
            <CardTitle sub="Annual net generation from nuclear plants, all sectors, GWh (EIA)" action={<Link className="link text-sm" href="/generation">Electricity Generation</Link>}>U.S. nuclear generation since 2001</CardTitle>
            <LineChart title="U.S. nuclear net generation" unit="GWh" zeroBased area series={[{ slot: 0, name: "Nuclear", data: pts(nuclear.series) }]} source={sourceLine(gen.provenance.generation)} />
          </Card>
        )}
        {gen && (
          <Card>
            <CardTitle sub="Nuclear net generation as a share of net generation from all sources, percent">Nuclear share of U.S. electricity</CardTitle>
            <LineChart title="Nuclear share of U.S. net generation" unit="percent" zeroBased series={[{ slot: 1, name: "Nuclear share", data: pts(gen.nuclear_share) }]} source={sourceLine(gen.provenance.generation)} />
            <p className="mt-2 text-xs text-muted">Computed by the Atlas from two EIA series (nuclear and all sources) for the same year and scope.</p>
          </Card>
        )}
        {states.length > 0 && (
          <Card>
            <CardTitle sub={`Nuclear share of in-state net generation, ${gen.states_period}. Select a bar to open the state's generation profile.`} action={<Link className="link text-sm" href="/atlas">Geographic Atlas</Link>}>States most reliant on nuclear electricity</CardTitle>
            <BarChart title={`Nuclear share of net generation by state, ${gen.states_period}`} unit="percent" horizontal labels categories={states.map((s: any) => s.name)}
              series={[{ name: "Nuclear share", data: states.map((s: any) => s.share) }]} links={states.map((s: any) => `/generation?region=${s.code}`)} source={sourceLine(gen.provenance.generation)} />
          </Card>
        )}
        {outage.length > 0 && (
          <Card>
            <CardTitle sub="Monthly average share of U.S. nuclear capacity offline (refuelling, maintenance or unplanned), percent" action={<Link className="link text-sm" href="/economy">Workforce and fleet</Link>}>Fleet capacity in outage</CardTitle>
            <LineChart title="U.S. nuclear fleet capacity in outage" unit="percent" zeroBased series={[{ slot: 3, name: "Capacity in outage", data: pts(outage) }]} source={sourceLine(fleet.provenance)} />
            <p className="mt-2 text-xs text-muted">Spring and autumn peaks reflect scheduled refuelling outages, which plants time for periods of lower electricity demand.</p>
          </Card>
        )}
        {recentMonthly.length > 0 && (
          <Card>
            <CardTitle sub="Monthly nuclear net generation, GWh. Recent months are preliminary.">The last five years, month by month</CardTitle>
            <LineChart title="U.S. monthly nuclear net generation" unit="GWh" series={[{ slot: 0, name: "Nuclear", data: pts(recentMonthly) }]} source={sourceLine(gen.provenance.generation)} />
          </Card>
        )}
        {top.length > 0 && (
          <Card>
            <CardTitle sub={`Nuclear share of national electricity generation, ${intl.period} (Ember)`} action={<Link className="link text-sm" href="/international">International Comparison</Link>}>Nuclear around the world</CardTitle>
            <BarChart title={`Nuclear share of electricity by country, ${intl.period}`} unit="percent" horizontal labels categories={top.map((c: any) => c.name)}
              series={[{ name: "Nuclear share", data: top.map((c: any) => c.value) }]} source={sourceLine(intl.provenance)} />
          </Card>
        )}
      </div>

      <Callout title="What this dashboard deliberately leaves out">
        The Atlas publishes no plant-, unit- or site-level information: no reactor lists, locations, inventories, security arrangements or operating details of real facilities. State is the finest geography. Fleet outage figures are national monthly averages computed by EIA from daily reports.
      </Callout>

      <section aria-labelledby="na">
        <h2 id="na" className="mb-1 text-lg font-semibold">Not available</h2>
        <p className="mb-3 text-sm text-muted">Indicators that are excluded by design or not yet ingested. They are shown as missing, never as zero.</p>
        <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">{o.not_available.map((n) => <NotAvailableCard key={n.label} label={n.label} reason={n.reason} />)}</div>
      </section>

      <Card>
        <CardTitle sub="Which datasets feed this dashboard" action={<Link className="link text-sm" href="/data">Data and methodology</Link>}>Data coverage</CardTitle>
        <ul className="grid grid-cols-1 gap-x-6 gap-y-1.5 text-sm sm:grid-cols-2">
          {o.datasets.map((d) => (
            <li key={d.slug} className="flex min-w-0 flex-wrap items-baseline justify-between gap-x-3 gap-y-1 border-b border-line/60 py-1">
              <span className="min-w-0 truncate">{d.name}</span>
              {d.loaded ? <Badge tone="positive">{formatValue(d.row_count, undefined, { compact: false })} rows · {d.retrieved_at}</Badge> : <Badge tone="caution">Not loaded</Badge>}
            </li>
          ))}
        </ul>
        <div className="mt-4"><SourceList sources={o.sector.sources} title="Sector definition sources" /></div>
      </Card>
    </div>
  );
}
