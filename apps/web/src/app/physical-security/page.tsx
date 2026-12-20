import type { Metadata } from "next";
import { Callout } from "@atlas/ui";
import { Library } from "@/components/Library";

export const metadata: Metadata = { title: "Physical Protection", description: "Physical protection principles for nuclear facilities and radioactive materials: the graded approach, deter-detect-delay-respond, insider threat mitigation, source and transport security." };
export default function Page() {
  return <Library href="/physical-security" table="guidance_topics" qs="?module=physical-security" title="Physical Protection" noun="topics" description="Physical protection principles for nuclear facilities and radioactive materials: the graded approach, deter-detect-delay-respond, insider threat mitigation, source and transport security."
    notice={<Callout title="General principles">Good-practice principles for organisations to adapt with qualified security professionals. The Atlas does not describe the security of any real site and contains nothing about bypassing protective measures.</Callout>} />;
}
