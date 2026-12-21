"use client";
import { useRouter } from "next/navigation";
import { Select } from "@atlas/ui";

/** Region selector that keeps the choice in the URL so the view can be shared. */
export function RegionPicker({ value, options, base }: { value: string; options: { value: string; label: string }[]; base: string }) {
  const router = useRouter();
  return <Select label="Region" value={value} options={options} onChange={(v) => router.push(v === "US" ? base : `${base}?region=${v}`)} />;
}
