import type { Metadata } from "next";
import Link from "next/link";
import { Badge, Callout, Card } from "@atlas/ui";
import { getList } from "@/components/content";
import { PageHeader, crumbsFor } from "@/components/PageHeader";

export const metadata: Metadata = { title: "Nuclear Fuel Cycle", description: "The stages that turn uranium ore into reactor fuel and manage it after use: mining, conversion, enrichment, fabrication, irradiation, storage, reprocessing policy, disposal and transport." };

const PHASES: [string, string][] = [["front_end", "Front end"], ["service", "In the reactor"], ["back_end", "Back end"], ["cross_cutting", "Throughout"]];

export default async function Page() {
  const list = await getList("fuel_cycle_stages");
  const items = [...list.items].sort((a: any, b: any) => (a.stage_order ?? 99) - (b.stage_order ?? 99));
  const known = new Set(PHASES.map(([k]) => k));
  const phases = [...PHASES, ...Array.from(new Set(items.map((i: any) => i.phase).filter((p: string) => p && !known.has(p)))).map((p) => [p, p] as [string, string])];
  return (
    <div className="space-y-5">
      <PageHeader title="Nuclear Fuel Cycle" crumbs={crumbsFor("/fuel-cycle")} badges={<Badge>{items.length} stages</Badge>}
        description="The journey of uranium from the ground to the reactor and on to storage and disposal. Select a stage to learn what happens there, which materials are involved and how it is regulated." />
      <Callout title="Conceptual and policy level only">The Atlas explains what each stage does and why it matters. It contains no process parameters for enrichment or reprocessing, no material quantities and no information about specific facilities.</Callout>
      <div className="space-y-4">
        {phases.map(([key, label]) => {
          const stages = items.filter((i: any) => i.phase === key);
          if (!stages.length) return null;
          return (
            <section key={key} aria-labelledby={`ph-${key}`}>
              <h2 id={`ph-${key}`} className="mb-2 text-lg font-semibold">{label}</h2>
              <ol className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
                {stages.map((s: any) => (
                  <li key={s.slug}>
                    <Link href={s.route} className="group flex h-full flex-col rounded-lg border border-line bg-surface p-4 hover:border-accent">
                      <span className="text-xs font-semibold text-muted">{s.stage_order != null ? `Stage ${s.stage_order}` : "Cross-cutting"}</span>
                      <span className="font-semibold group-hover:text-accent">{s.name}</span>
                      {s.summary && <span className="mt-1 line-clamp-4 text-sm text-muted">{s.summary}</span>}
                    </Link>
                  </li>
                ))}
              </ol>
            </section>
          );
        })}
      </div>
      <Card><p className="text-sm">Related: <Link className="link" href="/materials">Nuclear materials</Link> · <Link className="link" href="/waste">Radioactive waste</Link> · <Link className="link" href="/supply-chain">Supply chains</Link> · <Link className="link" href="/academy/the-nuclear-fuel-cycle">Course: The nuclear fuel cycle</Link></p></Card>
    </div>
  );
}
