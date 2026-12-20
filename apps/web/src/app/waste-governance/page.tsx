import type { Metadata } from "next";
import { Callout } from "@atlas/ui";
import { Library } from "@/components/Library";

export const metadata: Metadata = { title: "Waste Governance", description: "How the United States and other countries decide where and how to store and dispose of radioactive waste: consent-based siting, interim storage, repositories, funding and policy." };
export default function Page() {
  return <Library href="/waste-governance" table="guidance_topics" qs="?module=waste-governance" title="Waste Governance" noun="topics" description="How the United States and other countries decide where and how to store and dispose of radioactive waste: consent-based siting, interim storage, repositories, funding and policy."
    notice={<Callout title="Policy changes - check the date">Waste policy is evolving. Each topic carries a last-verified date and cites the official sources to check for the current status.</Callout>} />;
}
