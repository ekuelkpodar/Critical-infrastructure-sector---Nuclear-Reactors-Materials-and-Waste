import type { Metadata } from "next";
import Link from "next/link";
import { Callout, Card } from "@atlas/ui";
import { Library } from "@/components/Library";

export const metadata: Metadata = { title: "Nuclear Safety", description: "The principles that keep reactors and radioactive materials safe: defence in depth, the fundamental safety functions, safety culture, risk assessment and learning from experience." };

const LEVELS: [string, string][] = [
  ["Prevention", "Conservative design, quality construction and careful operation keep abnormal events from happening."],
  ["Control", "Monitoring and protection systems detect abnormal conditions and correct them before they escalate."],
  ["Safety systems", "Engineered safety features bring the plant to a safe state if an accident within the design basis occurs."],
  ["Severe accident management", "Strategies and equipment limit the progression and consequences of accidents beyond the design basis."],
  ["Emergency response", "Offsite emergency plans protect the public if a significant release were to occur."],
];

export default function Page() {
  return <Library href="/safety" table="safety_controls" title="Nuclear Safety" noun="safety topics"
    description="The principles that keep reactors and radioactive materials safe: defence in depth, the fundamental safety functions, safety culture, risk assessment and learning from experience."
    notice={<Callout title="Principles, not procedures">These topics explain how safety is achieved in general terms. They contain no plant-specific design, procedure or vulnerability information.</Callout>}
    before={() => (
      <Card>
        <h2 className="text-base font-semibold">Defence in depth: five levels</h2>
        <p className="mt-1 text-sm text-muted">The IAEA describes nuclear safety as successive, independent levels of protection, so that no single failure leads to harm. A teaching summary of IAEA Safety Standards (SF-1 and SSR-2/1).</p>
        <ol className="mt-3 grid gap-2 sm:grid-cols-5">
          {LEVELS.map(([t, d], i) => (
            <li key={t} className="rounded-lg border border-line p-3" style={{ borderTop: `4px solid var(--series-${(i % 8) + 1})` }}>
              <p className="text-xs font-semibold text-muted">Level {i + 1}</p><h3 className="text-sm font-semibold">{t}</h3><p className="mt-1 text-xs text-muted">{d}</p>
            </li>
          ))}
        </ol>
        <p className="mt-3 text-sm">Go deeper: <Link className="link" href="/safety/defense-in-depth">Defence in depth</Link> · <Link className="link" href="/incidents">Incident lessons</Link> · <Link className="link" href="/academy/nuclear-safety-principles">Course: Nuclear safety principles</Link></p>
      </Card>
    )} />;
}
