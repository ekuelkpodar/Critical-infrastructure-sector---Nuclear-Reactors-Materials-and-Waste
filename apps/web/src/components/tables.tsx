"use client";
import Link from "next/link";
import { DataTable, formatValue, suppressionLabel } from "@atlas/ui";

export function CrosswalkTable({ rows }: { rows: { system: string; code: string; title: string; note: string | null }[] }) {
  return <DataTable caption="Classification cross-reference" rows={rows} pageSize={20} columns={[{ key: "system", header: "System" }, { key: "code", header: "Code" }, { key: "title", header: "Title" }, { key: "note", header: "Note" }]} />;
}

export function IndustryTable({ rows, period }: { rows: { code: string; title: string; level: number; establishments: number | null }[]; period: string | null }) {
  return <DataTable caption="NAICS categories relevant to the sector" rows={rows} pageSize={60} dense initialSort={{ key: "code", dir: "asc" }} columns={[
    { key: "code", header: "NAICS", width: "6rem", cell: (r) => <Link className="link font-mono" href={`/industries/${r.code}`}>{r.code}</Link>, value: (r) => r.code },
    { key: "title", header: "Title", cell: (r) => <span style={{ paddingLeft: Math.max(0, r.level - 2) * 7 }}>{r.title}</span>, value: (r) => r.title },
    { key: "level", header: "Digits", align: "right", width: "5rem" },
    { key: "establishments", header: `Private establishments, QCEW (${period})`, align: "right", cell: (r) => r.establishments == null ? null : r.establishments.toLocaleString(), value: (r) => r.establishments },
  ]} />;
}

export type ObsTableRow = { label: string; period: string; value: number | null; unit: string; suppression_status: string; quality_flag?: string | null; href?: string };
export function ObsTable({ rows, caption, labelHeader = "Series", pageSize = 15 }: { rows: ObsTableRow[]; caption: string; labelHeader?: string; pageSize?: number }) {
  return <DataTable caption={caption} rows={rows} pageSize={pageSize} dense columns={[
    { key: "label", header: labelHeader, cell: (r) => r.href ? <Link className="link" href={r.href}>{r.label}</Link> : r.label, value: (r) => r.label },
    { key: "period", header: "Period" },
    { key: "value", header: "Value", align: "right", cell: (r) => r.value === null ? <span className="text-muted">{suppressionLabel(r.suppression_status) || "Missing"}</span> : formatValue(r.value, r.unit, { compact: false }), value: (r) => r.value },
    { key: "unit", header: "Unit" },
    { key: "quality_flag", header: "Source flag" },
  ]} />;
}

export type StateGenRow = { code: string; name: string; generation: number | null; share: number | null };
export function StateGenerationTable({ rows }: { rows: StateGenRow[] }) {
  return <DataTable caption="Nuclear generation and share by state" rows={rows} initialSort={{ key: "share", dir: "desc" }} columns={[
    { key: "name", header: "State", cell: (r) => <Link className="link" href={`/generation?region=${r.code}`}>{r.name}</Link>, value: (r) => r.name },
    { key: "generation", header: "Nuclear generation (GWh)", align: "right", value: (r) => r.generation, cell: (r) => formatValue(r.generation, "GWh", { compact: false }) },
    { key: "share", header: "Share of in-state generation", align: "right", value: (r) => r.share, cell: (r) => formatValue(r.share, "percent") },
  ]} />;
}

export type ValueRow = { code: string; name: string; value: number | null; suppression_status?: string; href?: string };
export function ValueTable({ rows, caption, labelHeader, valueHeader, unit }: { rows: ValueRow[]; caption: string; labelHeader: string; valueHeader: string; unit: string }) {
  return <DataTable caption={caption} rows={rows} initialSort={{ key: "value", dir: "desc" }} columns={[
    { key: "name", header: labelHeader, cell: (r) => r.href ? <Link className="link" href={r.href}>{r.name}</Link> : r.name, value: (r) => r.name },
    { key: "value", header: valueHeader, align: "right", value: (r) => r.value,
      cell: (r) => r.value === null ? <span className="text-muted">{suppressionLabel(r.suppression_status ?? "not_available") || "Missing"}</span> : formatValue(r.value, unit, { compact: false }) },
  ]} />;
}

export type IsotopeRow = { slug: string; name: string; symbol: string | null; half_life: string | null; half_life_seconds: number | null; decay_modes: string[]; origin: string | null; category: string | null };
export function IsotopeTable({ rows }: { rows: IsotopeRow[] }) {
  return <DataTable caption="Radionuclides profiled in the Atlas" rows={rows} pageSize={40} initialSort={{ key: "half_life_seconds", dir: "asc" }} columns={[
    { key: "symbol", header: "Radionuclide", cell: (r) => <Link className="link font-medium" href={`/isotopes/${r.slug}`}>{r.symbol ?? r.name}</Link>, value: (r) => r.symbol ?? r.name },
    { key: "category", header: "Main use" },
    { key: "half_life_seconds", header: "Half-life", align: "right", cell: (r) => r.half_life ?? "—", value: (r) => r.half_life_seconds },
    { key: "decay_modes", header: "Decay", cell: (r) => r.decay_modes.join(", ") || "—", value: (r) => r.decay_modes.join(", ") },
    { key: "origin", header: "Origin", cell: (r) => r.origin ? r.origin.replace(/_/g, " ") : "—", value: (r) => r.origin },
  ]} />;
}
