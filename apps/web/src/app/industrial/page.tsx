import type { Metadata } from "next";
import { Callout } from "@atlas/ui";
import { ApplicationModule } from "@/components/ApplicationModule";

export const metadata: Metadata = { title: "Industrial Applications", description: "How industry uses radiation: radiography and gauging, sterilisation of medical devices, food irradiation, well logging, consumer products and pest control." };
export default function Page() {
  return <ApplicationModule href="/industrial" title="Industrial Applications" segment="industrial-applications" domains={["industry"]}
    notice={<Callout title="Sealed sources need security">Many industrial uses rely on sealed radioactive sources. The Atlas explains how they are licensed and secured in general; it holds no information about specific licensees, devices or locations.</Callout>} />;
}
