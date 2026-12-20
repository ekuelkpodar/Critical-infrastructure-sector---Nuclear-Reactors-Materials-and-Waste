import Link from "next/link";
import type { Metadata } from "next";
import { Badge, Callout, Card, CardTitle, SourceList, formatValue } from "@atlas/ui";
import { LinkCard } from "@/components/content";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { api } from "@/lib/api";

export const metadata: Metadata = { title: "Industry Ecosystem", description: "The structure of the Nuclear Reactors, Materials, and Waste Sector: nuclear electric power generation plus the fuel cycle, medical, industrial, research, engineering and waste activities classified under broader codes." };

export default async function Ecosystem() {
  const d = await api<any>("/industries");
  const core = d.industries.find((i: any) => i.nuclear_specific);
  const others = d.industries.filter((i: any) => i.level >= 4 && !i.nuclear_specific);
  return (
    <div className="space-y-6">
      <PageHeader title="Industry Ecosystem" crumbs={crumbsFor("/ecosystem")} badges={<><Badge tone="accent">NAICS 2022</Badge><Badge>{d.industries.length} classification codes</Badge><Badge>{d.ecosystem.length} ecosystem categories</Badge></>}
        description="Nuclear electric power generation (NAICS 221113) is the only nuclear-specific industry code. The rest of the sector — mining and conversion, fuel fabrication, isotope production, nuclear medicine, engineering, research, transport and waste — is counted inside broader codes." />
      <Callout title="One code is nuclear; the others only contain nuclear activity">{d.note}</Callout>
      <div className="grid gap-5 xl:grid-cols-[minmax(0,2fr)_minmax(0,3fr)]">
        {core && (
          <Card>
            <CardTitle sub="The statistical core of the sector" action={<Link className="link text-sm" href={`/industries/${core.code}`}>Profile</Link>}>{core.code} {core.title}</CardTitle>
            <p className="text-sm text-muted">{core.description}</p>
            <dl className="mt-4">
              <dt className="text-xs text-muted">Private-ownership establishments (QCEW reporting units)</dt>
              <dd className="num text-2xl font-semibold">{formatValue(core.establishments ?? null, "establishments")}</dd>
              <dd className="text-xs text-muted">{d.establishments_period ?? "Period not available"} · BLS QCEW</dd>
            </dl>
          </Card>
        )}
        <Card>
          <CardTitle sub="Broader codes that contain part of the sector's activity" action={<Link className="link text-sm" href="/industries">Full taxonomy</Link>}>Related industries</CardTitle>
          <ul className="divide-y divide-line">
            {others.map((g: any) => (
              <li key={g.code} className="py-2.5">
                <Link href={`/industries/${g.code}`} className="group flex items-baseline gap-3">
                  <span className="num w-16 shrink-0 font-mono text-sm text-muted">{g.code}</span>
                  <span className="min-w-0 flex-1"><span className="font-medium group-hover:text-accent">{g.title}</span><span className="line-clamp-2 block text-sm text-muted">{g.description}</span></span>
                </Link>
              </li>
            ))}
          </ul>
        </Card>
      </div>
      <section aria-labelledby="wider">
        <h2 id="wider" className="text-lg font-semibold">Ecosystem categories</h2>
        <p className="mb-3 mt-1 max-w-[80ch] text-sm text-muted">The kinds of organisations that make up the sector, from uranium recovery to waste disposal. Each profile lists the NAICS codes it is cross-referenced to. These are generic categories, not lists of companies or sites.</p>
        <ul className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
          {d.ecosystem.map((e: any) => (
            <li key={e.slug}><LinkCard href={e.route} title={e.name} meta={e.crosswalk.slice(0, 4).map((c: any) => <Badge key={c.code} title={c.title}>NAICS {c.code}</Badge>)}>{e.summary}</LinkCard></li>
          ))}
        </ul>
      </section>
      <Card><SourceList sources={d.sources} /></Card>
    </div>
  );
}
