import Link from "next/link";
import type { Observation } from "@atlas/types";
import { StatCard } from "@atlas/ui";
import { apiOrNull } from "@/lib/api";

/** Headline statistics for the NAICS categories a segment maps to. Only nuclear-specific series are shown. */
export async function SegmentStats({ codes }: { codes: string[] }) {
  const inds = (await Promise.all(codes.map((c) => apiOrNull<any>(`/industries/${c}`).catch(() => null)))).filter(Boolean);
  const cards: { code: string; title: string; o: Observation }[] = [];
  for (const ind of inds) for (const s of ind.statistics) {
    if (["establishments", "employment", "average-annual-pay"].includes(s.metric) && String(s.entity_key).endsWith(":private")) cards.push({ code: ind.code, title: ind.title, o: s.latest });
  }
  if (!cards.length) return <p className="rounded-lg border border-dashed border-line bg-surface p-4 text-sm text-muted">No nuclear-specific statistics are available for this segment. The NAICS categories it maps to ({codes.join(", ") || "none"}) also contain non-nuclear activity, so the Atlas does not present their totals as nuclear figures. This is missing data, not zero.</p>;
  return (
    <section aria-label="Segment statistics">
      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
        {cards.slice(0, 6).map((c) => <StatCard key={`${c.code}-${c.o.metric.slug}`} kpi={{ id: c.o.metric.slug, label: `${c.o.metric.name} · NAICS ${c.code} (private)`, group: "", note: null, observation: c.o }} />)}
      </div>
      <p className="mt-2 text-xs text-muted">BLS QCEW for <Link className="link" href="/industries/221113">NAICS 221113</Link>, private ownership. Other parts of this segment are classified in broader industries and are not counted here.</p>
    </section>
  );
}
