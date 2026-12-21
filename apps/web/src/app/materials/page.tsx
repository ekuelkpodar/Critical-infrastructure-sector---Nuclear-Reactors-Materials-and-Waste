import type { Metadata } from "next";
import { Callout } from "@atlas/ui";
import { Library } from "@/components/Library";

export const metadata: Metadata = { title: "Nuclear Materials", description: "The fuels, coolants, moderators and structural materials that reactors and the fuel cycle depend on - what they are, what they are used for and why their supply matters." };
export default function Page() {
  return <Library href="/materials" table="materials" title="Nuclear Materials" noun="materials"
    description="The fuels, coolants, moderators and structural materials that reactors and the fuel cycle depend on - what they are, what they are used for and why their supply matters."
    notice={<Callout title="Material categories, not inventories">The Atlas describes categories of material. It holds no quantities, locations, transport details or safeguards information for any real material.</Callout>} />;
}
