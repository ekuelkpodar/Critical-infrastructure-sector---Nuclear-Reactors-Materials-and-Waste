import Link from "next/link";
import type { Metadata } from "next";
import { Callout } from "@atlas/ui";
import { Library } from "@/components/Library";

export const metadata: Metadata = { title: "Regulatory Intelligence", description: "Laws, regulations, programs, standards and guidance relevant to the Nuclear Reactors, Materials, and Waste Sector, each with its current status, issuing authority and official source." };
const TYPES = [["law", "Law"], ["regulation", "Regulation"], ["executive_order", "Executive order"], ["treaty", "Treaty or convention"], ["voluntary_standard", "Voluntary standard"], ["guidance", "Guidance"]];
export default function Page() {
  return <Library href="/regulations" table="regulatory_documents" title="Regulatory Intelligence" noun="documents" metaKeys={[{ key: "issuing_authority", tone: "neutral" }]}
    facets={[{ key: "doc_type", label: "Type", values: TYPES.map(([value, label]) => ({ value, label })) }, { key: "category", label: "Area" }]}
    description="The laws, regulations, programs, voluntary standards and guidance that shape nuclear safety, security, safeguards, radiation protection and environmental protection. Every entry records its current status and when that status was last verified."
    notice={<>
      <Callout title="Status changes: check the date">Nuclear regulation is changing quickly. The NRC published its technology-inclusive framework for advanced reactors (10 CFR Part 53) as a final rule in 2026, and several rulemakings directed by the May 2025 executive orders were still proposals when last verified. Each record states its legal status and verification date. <Link className="link" href="/regulations/10-cfr-53">Read the Part 53 record</Link>.</Callout>
      <Callout tone="caution" title="Not legal advice">Summaries are educational. Standards are described, not reproduced. Nothing in the Atlas determines whether an organisation complies with any requirement.</Callout>
    </>} />;
}
