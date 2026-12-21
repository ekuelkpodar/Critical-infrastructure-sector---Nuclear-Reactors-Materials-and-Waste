import type { Metadata } from "next";
import Link from "next/link";
import { Card } from "@atlas/ui";
import { ApplicationModule, MedicalNotice } from "@/components/ApplicationModule";

export const metadata: Metadata = { title: "Nuclear Medicine", description: "How radioactive materials are used to diagnose and treat disease: SPECT and PET imaging, radioiodine and radioligand therapy, brachytherapy and external beam therapy, and the isotope supply chain behind them." };

const STEPS: [string, string][] = [
  ["Produce", "Reactors and cyclotrons irradiate target materials to make medical radionuclides."],
  ["Process", "Hot cells extract and purify isotopes and load generators, such as Mo-99/Tc-99m."],
  ["Dispense", "Nuclear pharmacies prepare patient doses, often the same day because of short half-lives."],
  ["Image or treat", "Hospitals use gamma cameras, PET scanners and targeted therapies under radiation safety licences."],
];

export default function Page() {
  return <ApplicationModule href="/medicine" title="Nuclear Medicine" segment="nuclear-medicine" domains={["medicine"]} notice={<MedicalNotice />}
    extra={<Card>
      <h2 className="text-base font-semibold">From reactor to patient</h2>
      <ol className="mt-3 grid gap-2 sm:grid-cols-2 xl:grid-cols-4">{STEPS.map(([t, d], i) => <li key={t} className="rounded-lg border border-line p-3" style={{ borderLeft: `4px solid var(--series-${i + 1})` }}><h3 className="text-sm font-semibold">{i + 1}. {t}</h3><p className="mt-1 text-sm text-muted">{d}</p></li>)}</ol>
      <p className="mt-3 text-sm">Many short-lived isotopes cannot be stockpiled, so a single production outage can disrupt care - see <Link className="link" href="/resilience/isotope-supply-resilience">isotope supply resilience</Link>, the <Link className="link" href="/incidents/mo-99-shortage-2009">2009 Mo-99 shortage</Link> and the <Link className="link" href="/simulation?model=isotope-supply-disruption">supply disruption simulation</Link>.</p>
    </Card>} />;
}
