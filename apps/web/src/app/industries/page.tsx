import type { Metadata } from "next";
import { Badge, Callout, Card, CardTitle, SourceList } from "@atlas/ui";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { IndustryTable } from "@/components/tables";
import { api } from "@/lib/api";

export const metadata: Metadata = { title: "Industry Classification", description: "The NAICS codes relevant to the Nuclear Reactors, Materials, and Waste Sector, and what each one does and does not cover." };

export default async function Industries() {
  const d = await api<any>("/industries");
  return (
    <div className="space-y-6">
      <PageHeader title="Industry Classification" crumbs={crumbsFor("/industries")} badges={<><Badge tone="accent">NAICS 2022</Badge><Badge>{d.industries.length} codes</Badge></>}
        description="Official statistics group establishments by their main activity. Only one code, 221113 Nuclear Electric Power Generation, is specific to nuclear technology; the others listed here contain part of the sector together with unrelated activity." />
      <Callout title="Read codes carefully">{d.note}</Callout>
      <Card>
        <CardTitle sub="Sortable. A dash means no count is loaded for that code — it does not mean zero. Only 221113 has a nuclear-specific count.">Codes relevant to the sector</CardTitle>
        <IndustryTable rows={d.industries} period={d.establishments_period} />
      </Card>
      <Card><SourceList sources={d.sources} /></Card>
    </div>
  );
}
