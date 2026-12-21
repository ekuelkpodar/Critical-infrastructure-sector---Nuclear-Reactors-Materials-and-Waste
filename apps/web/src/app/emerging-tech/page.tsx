import type { Metadata } from "next";
import { Callout } from "@atlas/ui";
import { Library } from "@/components/Library";

export const metadata: Metadata = { title: "Emerging Technologies", description: "Technologies shaping the future of the nuclear sector: accident-tolerant fuel, advanced manufacturing, digital twins, AI in operations, online monitoring, robotics, nuclear hydrogen and fusion." };
export default function Page() {
  return <Library href="/emerging-tech" table="technologies" title="Emerging Technologies" noun="technologies" filter={(i) => i.category === "Emerging technologies"} facets={[]}
    description="Where nuclear technology is heading - new fuels, digital tools, robotics, cogeneration and fusion - with what each could change and what still has to be proven."
    notice={<Callout title="Maturity varies">These technologies are at different stages, from commercial to experimental. Profiles describe potential and open questions and are not forecasts or investment advice.</Callout>} />;
}
