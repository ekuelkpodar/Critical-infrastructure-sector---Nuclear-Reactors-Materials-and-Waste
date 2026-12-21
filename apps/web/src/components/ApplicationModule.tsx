import type { ReactNode } from "react";
import Link from "next/link";
import { Badge, Callout, Card, SourceList } from "@atlas/ui";
import { DetailSections, getDetail, getList } from "./content";
import { ContentBrowser } from "./ContentBrowser";
import { PageHeader, crumbsFor } from "./PageHeader";

/** A module built from one segment profile plus the applications in its domain(s). */
export async function ApplicationModule({ href, title, segment, domains, notice, extra }: { href: string; title: string; segment: string; domains: string[]; notice: ReactNode; extra?: ReactNode }) {
  const [seg, apps] = await Promise.all([getDetail("segments", segment), getList("applications")]);
  const items = apps.items.filter((i: any) => domains.includes(i.domain));
  return (
    <div className="space-y-5">
      <PageHeader title={title} crumbs={crumbsFor(href)} description={seg?.summary ?? undefined} badges={<><Badge>{items.length} applications</Badge>{seg?.last_verified && <Badge tone="positive">Last verified {seg.last_verified}</Badge>}</>} />
      {notice}
      {extra}
      <section aria-labelledby="apps">
        <h2 id="apps" className="mb-2 text-lg font-semibold">Applications</h2>
        <ContentBrowser items={items} noun="applications" />
      </section>
      {seg && (
        <div className="grid gap-5 lg:grid-cols-[minmax(0,1fr)_320px]">
          <Card><DetailSections details={seg.details} order={["what_it_is", "why_it_matters", "major_activities", "value_chain", "key_uses", "trends", "sustainability"]} /></Card>
          <aside className="space-y-4"><Card><SourceList sources={seg.sources} /><p className="mt-3 text-xs text-muted">Educational summary. See also the <Link className="link" href="/isotopes">Radionuclide Explorer</Link>.</p></Card></aside>
        </div>
      )}
    </div>
  );
}

export const MedicalNotice = () => <Callout title="Education, not medical advice">Descriptions explain how procedures work in general. Decisions about any individual&apos;s care belong with their clinicians.</Callout>;
