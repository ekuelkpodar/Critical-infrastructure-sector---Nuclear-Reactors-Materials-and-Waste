import type { Metadata } from "next";
import { Callout } from "@atlas/ui";
import { ApplicationModule } from "@/components/ApplicationModule";

export const metadata: Metadata = { title: "Scientific Research", description: "Research reactors, neutron science, isotope production, materials testing, radiocarbon dating, environmental tracers and space power." };
export default function Page() {
  return <ApplicationModule href="/science" title="Scientific Research" segment="scientific-research" domains={["research", "energy_space"]}
    notice={<Callout title="Research at a conceptual level">Descriptions of research facilities are generic. User programmes at national laboratories publish their own access information.</Callout>} />;
}
