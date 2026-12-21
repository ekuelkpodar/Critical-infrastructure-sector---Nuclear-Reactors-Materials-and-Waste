import type { Metadata } from "next";
import { Callout } from "@atlas/ui";
import { Library } from "@/components/Library";

export const metadata: Metadata = { title: "Environmental Stewardship", description: "Lifecycle emissions, land and water use, effluent and groundwater monitoring, the legacy of uranium mining, and how sites are restored after use." };
export default function Page() {
  return <Library href="/environment" table="guidance_topics" qs="?module=environment" title="Environmental Stewardship" noun="topics" description="Lifecycle emissions, land and water use, effluent and groundwater monitoring, the legacy of uranium mining, and how sites are restored after use."
    notice={<Callout title="Educational summaries">Environmental monitoring results for individual sites are published by licensees, the NRC and states; the Atlas does not reproduce site-level data.</Callout>} />;
}
