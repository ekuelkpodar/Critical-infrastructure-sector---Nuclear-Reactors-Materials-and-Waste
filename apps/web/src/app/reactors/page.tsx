import type { Metadata } from "next";
import Link from "next/link";
import { Callout, Card } from "@atlas/ui";
import { Library } from "@/components/Library";

export const metadata: Metadata = { title: "Reactor Technologies", description: "How nuclear reactors work and how the main designs differ - light water, heavy water, gas-cooled, fast, molten salt, small modular, microreactors and fusion concepts." };

const STEPS: [string, string][] = [
  ["Fission", "Uranium nuclei split when they absorb neutrons, releasing heat and more neutrons that sustain a controlled chain reaction."],
  ["Moderation and control", "A moderator slows neutrons so they cause more fissions; control rods and coolant chemistry keep the reaction steady."],
  ["Heat transfer", "A coolant - water, heavy water, gas, liquid metal or molten salt - carries heat away from the fuel."],
  ["Electricity", "The heat makes steam (directly or through a steam generator) that spins a turbine and generator, just as in other thermal plants."],
];

export default function Page() {
  return <Library href="/reactors" table="reactor_designs" title="Reactor Technologies" noun="reactor designs"
    description="How nuclear reactors work and how the main designs differ - from the light water reactors that make up the U.S. fleet to advanced reactors and fusion concepts."
    facets={[{ key: "category", label: "Family" }, { key: "deployment_status", label: "Status", values: [["operating", "Operating"], ["demonstration", "Demonstration"], ["in_development", "In development"], ["concept", "Concept"], ["historical", "Historical"]].map(([value, label]) => ({ value, label })) }]} metaKeys={[{ key: "coolant", label: "Coolant", tone: "neutral" }]}
    notice={<Callout title="Conceptual descriptions">Reactor families are explained at the level of public textbooks and regulator explainers. No design-specific security, safeguards or vulnerability information is included.</Callout>}
    before={() => (
      <Card>
        <h2 className="text-base font-semibold">How a power reactor makes electricity</h2>
        <ol className="mt-3 grid gap-2 sm:grid-cols-2 xl:grid-cols-4">
          {STEPS.map(([t, d], i) => <li key={t} className="rounded-lg border border-line p-3" style={{ borderLeft: `4px solid var(--series-${i + 1})` }}><h3 className="text-sm font-semibold">{i + 1}. {t}</h3><p className="mt-1 text-sm text-muted">{d}</p></li>)}
        </ol>
        <p className="mt-3 text-sm">Go deeper: <Link className="link" href="/academy/how-reactors-work">Course: How reactors work</Link> · <Link className="link" href="/fuel-cycle">The fuel cycle</Link> · <Link className="link" href="/segments/advanced-reactors">Advanced reactors and SMRs</Link></p>
      </Card>
    )} />;
}
