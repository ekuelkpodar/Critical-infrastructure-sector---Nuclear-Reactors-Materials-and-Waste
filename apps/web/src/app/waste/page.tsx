import type { Metadata } from "next";
import Link from "next/link";
import { Callout, Card } from "@atlas/ui";
import { Library } from "@/components/Library";

export const metadata: Metadata = { title: "Radioactive Waste", description: "The classes of radioactive waste in U.S. law and the IAEA scheme - spent fuel, high-level, transuranic, low-level and others - and how each is stored and disposed of." };
export default function Page() {
  return <Library href="/waste" table="waste_classes" title="Radioactive Waste" noun="waste classes"
    description="The classes of radioactive waste in U.S. law and in the international (IAEA) scheme, and how each is stored and disposed of."
    facets={[{ key: "category", label: "Category" }, { key: "jurisdiction", label: "Scheme" }]}
    notice={<Callout title="Classes, not inventories">The Atlas explains waste classes and management pathways. It holds no site inventories, storage locations or shipment information.</Callout>}
    before={() => (
      <Card>
        <h2 className="text-base font-semibold">Two ways to classify waste</h2>
        <div className="mt-2 grid gap-4 md:grid-cols-2 text-sm">
          <div><h3 className="font-semibold">United States: largely by origin</h3><p className="text-muted">U.S. law defines spent fuel, high-level waste, transuranic waste, mill tailings and low-level waste mainly by where the waste comes from. Low-level waste is then divided into Classes A, B and C by radionuclide concentration (10 CFR 61.55).</p></div>
          <div><h3 className="font-semibold">IAEA: by the isolation needed</h3><p className="text-muted">The international scheme (GSG-1) groups waste by how long and how well it must be isolated, and links each class to a disposal route - from decay storage to deep geologic disposal.</p></div>
        </div>
        <p className="mt-3 text-sm">Go deeper: <Link className="link" href="/waste-governance">Waste governance</Link> · <Link className="link" href="/fuel-cycle/geologic-disposal">Geologic disposal</Link> · <Link className="link" href="/academy/radioactive-waste-management">Course: Radioactive waste management</Link></p>
      </Card>
    )} />;
}
