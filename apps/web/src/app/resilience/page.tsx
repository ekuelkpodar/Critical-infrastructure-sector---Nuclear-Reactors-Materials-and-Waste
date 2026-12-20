import type { Metadata } from "next";
import { Callout } from "@atlas/ui";
import { Library } from "@/components/Library";

export const metadata: Metadata = { title: "Resilience", description: "Resilience of the nuclear sector: grid reliability, fuel and isotope supply, workforce, climate adaptation, long-term operation, design for continuity, supply chain strategies, people and communication." };
export default function Page() {
  return <Library href="/resilience" table="guidance_topics" qs="?module=resilience" title="Resilience" noun="topics" description="Resilience of the nuclear sector: grid reliability, fuel and isotope supply, workforce, climate adaptation, long-term operation, design for continuity, supply chain strategies, people and communication."
    notice={<Callout title="General principles">Concepts and prompts for planning. Try the ideas on fictional systems in the Simulation Laboratory.</Callout>} />;
}
