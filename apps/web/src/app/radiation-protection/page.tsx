import type { Metadata } from "next";
import { Callout } from "@atlas/ui";
import { Library } from "@/components/Library";

export const metadata: Metadata = { title: "Radiation Protection", description: "What radiation dose means, where everyday exposure comes from, how dose limits work, and the time-distance-shielding principles behind ALARA." };
export default function Page() {
  return <Library href="/radiation-protection" table="guidance_topics" qs="?module=radiation-protection" title="Radiation Protection" noun="topics" description="What radiation dose means, where everyday exposure comes from, how dose limits work, and the time-distance-shielding principles behind ALARA."
    notice={<Callout title="Education, not medical advice">Questions about your own medical exposure belong with your physician or a medical physicist. In a radiological emergency, follow instructions from local officials.</Callout>} />;
}
