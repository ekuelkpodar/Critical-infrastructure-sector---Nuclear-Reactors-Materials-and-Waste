import type { Metadata } from "next";
import { Suspense } from "react";
import { Badge, Callout, Loading } from "@atlas/ui";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { StatExplorer } from "@/components/StatExplorer";

export const metadata: Metadata = { title: "Economic Intelligence", description: "Employment, wages and establishments in nuclear electric power generation (NAICS 221113) from the BLS Quarterly Census of Employment and Wages, nationally and by state." };

export default function Page() {
  return (
    <div>
      <PageHeader title="Economic Intelligence" crumbs={crumbsFor("/economy")} badges={<Badge tone="accent">Public statistics</Badge>} description="Employment, wages and establishments in nuclear electric power generation (NAICS 221113) from the BLS Quarterly Census of Employment and Wages, nationally and by state." />
      <div className="mb-5"><Callout title="Choose the right dataset">These figures cover only establishments classified as nuclear electric power generation. Contractors, fuel cycle companies, vendors, nuclear medicine and the national laboratories are counted in other industries and are not included. Private and federally owned establishments are separate series and are never added together. Many state values are withheld by BLS to protect confidentiality; withheld values are shown as missing, not zero. Revenue, output and investment figures are not loaded.</Callout></div>
      <Suspense fallback={<Loading />}><StatExplorer domains={["economic"]} defaultMetric="employment" /></Suspense>
    </div>
  );
}
