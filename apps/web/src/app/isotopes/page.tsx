import type { Metadata } from "next";
import Link from "next/link";
import { Badge, Callout, Card, CardTitle } from "@atlas/ui";
import { BarChart } from "@/components/charts";
import { getList } from "@/components/content";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { IsotopeTable } from "@/components/tables";

export const metadata: Metadata = { title: "Radionuclide Explorer", description: "Half-lives, decay modes and uses of the radionuclides that matter in medicine, industry, research, energy and the environment." };

export default async function Page() {
  const list = await getList("radionuclides");
  const rows = list.items.map((i: any) => ({ slug: i.slug, name: i.name, symbol: i.symbol, half_life: i.half_life, half_life_seconds: i.half_life_seconds, decay_modes: i.decay_modes ?? [], origin: i.origin, category: i.category }));
  const timed = rows.filter((r) => r.half_life_seconds).sort((a, b) => a.half_life_seconds! - b.half_life_seconds!);
  return (
    <div className="space-y-5">
      <PageHeader title="Radionuclide Explorer" crumbs={crumbsFor("/isotopes")} badges={<Badge>{rows.length} radionuclides</Badge>}
        description="Half-lives span from minutes to billions of years. That single number shapes how an isotope is produced, shipped, used and managed as waste. Select a radionuclide to see its decay curve and uses." />
      <Callout title="Reference physics, from evaluated nuclear data">Half-lives and decay modes are taken from evaluated nuclear data (NNDC and IAEA LiveChart). The Atlas holds no information about where any radioactive material is located.</Callout>
      <Card>
        <CardTitle sub="Half-life on a logarithmic scale, expressed as log10 of seconds. Hover for the half-life in everyday units.">From minutes to billions of years</CardTitle>
        <BarChart title="Half-lives of profiled radionuclides (log10 seconds)" unit="log10 s" horizontal categories={timed.map((r) => `${r.symbol} (${r.half_life})`)}
          series={[{ name: "log10 of half-life in seconds", data: timed.map((r) => Math.round(Math.log10(r.half_life_seconds!) * 100) / 100) }]} links={timed.map((r) => `/isotopes/${r.slug}`)}
          source="NNDC / IAEA LiveChart evaluated half-lives, as recorded in the Atlas" />
        <p className="mt-2 text-xs text-muted">For scale: 1 hour ≈ 3.6, 1 day ≈ 4.9, 1 year ≈ 7.5, 1,000 years ≈ 10.5 and 1 billion years ≈ 16.5 on this axis.</p>
      </Card>
      <Card><IsotopeTable rows={rows} /></Card>
      <p className="text-sm">Related: <Link className="link" href="/medicine">Nuclear medicine</Link> · <Link className="link" href="/radiation-protection">Radiation protection</Link> · <Link className="link" href="/academy/radiation-basics">Course: Radiation basics</Link></p>
    </div>
  );
}
