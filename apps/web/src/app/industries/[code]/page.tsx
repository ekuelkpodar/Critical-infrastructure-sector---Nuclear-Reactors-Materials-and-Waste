import Link from "next/link";
import { notFound } from "next/navigation";
import type { Metadata } from "next";
import type { Observation } from "@atlas/types";
import { Badge, Card, CardTitle, SourceList, StatCard } from "@atlas/ui";
import { LineChart } from "@/components/charts";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { apiOrNull } from "@/lib/api";
import { sourceLine } from "@/lib/series";

type P = { params: Promise<{ code: string }> };
type Stat = { metric: string; entity_key: string; entity_label: string; dataset: string; latest: Observation; series: { period: string; value: number | null }[] };
const get = (code: string) => apiOrNull<any>(`/industries/${encodeURIComponent(code)}`);
export async function generateMetadata({ params }: P): Promise<Metadata> {
  const d = await get((await params).code).catch(() => null);
  return d ? { title: `NAICS ${d.code} ${d.title}`, description: d.description } : { title: "Not found" };
}

export default async function Industry({ params }: P) {
  const d = await get((await params).code);
  if (!d) notFound();
  const stats: Stat[] = d.statistics;
  const head = stats.filter((s) => ["employment", "establishments", "average-annual-pay", "total-annual-wages"].includes(s.metric));
  const emp = stats.filter((s) => s.metric === "employment" && s.series.length > 2);
  return (
    <div className="space-y-6">
      <PageHeader title={`${d.code} ${d.title}`} description={d.description} crumbs={[...crumbsFor("/industries").slice(0, 2), { href: "/industries", label: "Industry Classification" }, ...d.ancestors.slice(1).map((a: any) => ({ href: `/industries/${a.code}`, label: a.code })), { label: d.code }]}
        badges={<><Badge tone="accent">{d.classification_system.replace("NAICS", "NAICS ")}</Badge><Badge>{d.level}-digit {d.level === 2 ? "sector" : d.level === 4 ? "industry group" : "industry"}</Badge>{d.nuclear_specific ? <Badge tone="accent">Nuclear-specific code</Badge> : <Badge>Contains non-nuclear activity</Badge>}</>} />
      {head.length > 0 ? (
        <section aria-label="Key statistics" className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
          {head.map((s) => <StatCard key={`${s.metric}-${s.entity_key}`} kpi={{ id: s.metric, label: `${s.latest.metric.name} (${s.entity_label})`, group: "", note: null, observation: s.latest }} />)}
        </section>
      ) : <Card><p className="text-sm text-muted">No statistics are loaded for this code. The Atlas loads QCEW only for 221113, because counts for broader codes would mix nuclear and non-nuclear activity. This is missing data, not zero.</p></Card>}
      {emp.length > 0 && <Card><CardTitle sub="Annual average employment, BLS QCEW. Private and federal ownership are separate series; suppressed years are gaps.">Employment over time</CardTitle>
        <LineChart title={`Employment, NAICS ${d.code}`} unit="employees" series={emp.map((s) => ({ name: s.entity_label, data: s.series.map((p) => [p.period, p.value]) }))} source={sourceLine(emp[0].latest)} /></Card>}
      <div className="grid gap-5 lg:grid-cols-3">
        <Card>
          <h2 className="mb-2 text-base font-semibold">Example activities</h2>
          {d.examples?.length ? <ul className="list-disc space-y-1 pl-5 text-sm">{d.examples.map((e: string) => <li key={e}>{e}</li>)}</ul> : <p className="text-sm text-muted">No examples recorded.</p>}
          {d.segments.length > 0 && <p className="mt-3 text-sm">Deep dive: {d.segments.map((s: any) => <Link key={s.slug} className="link" href={s.route}>{s.name}</Link>)}</p>}
          {d.has_state_data && <p className="mt-2 text-sm"><Link className="link" href={`/atlas?metric=employment&entity=naics:${d.code}:private`}>See this industry on the map</Link></p>}
        </Card>
        <Card>
          <h2 className="mb-2 text-base font-semibold">{d.children.length ? "Categories within" : "Position in the taxonomy"}</h2>
          {d.children.length ? <ul className="space-y-1.5 text-sm">{d.children.map((c: any) => <li key={c.code}><Link className="link" href={`/industries/${c.code}`}><span className="font-mono">{c.code}</span> {c.title}</Link></li>)}</ul>
            : <p className="text-sm text-muted">This is the most detailed level. Parent: {d.ancestors.length ? <Link className="link" href={`/industries/${d.ancestors.at(-1).code}`}>{d.ancestors.at(-1).code} {d.ancestors.at(-1).title}</Link> : "none"}.</p>}
        </Card>
        <Card>
          <h2 className="mb-2 text-base font-semibold">Ecosystem categories using this code</h2>
          {d.ecosystem.length ? <ul className="space-y-1.5 text-sm">{d.ecosystem.map((c: any) => <li key={c.slug}><Link className="link" href={c.route}>{c.name}</Link>{c.note && <span className="block text-xs text-muted">{c.note}</span>}</li>)}</ul> : <p className="text-sm text-muted">No ecosystem category is cross-referenced to this code.</p>}
          <p className="mt-2 text-xs text-muted">Editorial cross-reference for learning; not a statement about any establishment.</p>
        </Card>
      </div>
      <Card><SourceList sources={d.sources} /></Card>
    </div>
  );
}
