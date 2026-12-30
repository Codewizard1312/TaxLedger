"use client";

import React from "react";
import { formatINR } from "@/lib/format";
import { Notice, NumberField, PageHeader, StatCard } from "@/components/ui";
import { useTax } from "@/components/TaxContext";

const SAMPLE_CREDITS = [
  { deductor: "Apex InfoSystems Pvt Ltd", tan: "DMTA10001A", sec: "192 (Salary)", q: "Q1–Q4", paid: 1850000, tax: 158000, status: "Matched" },
  { deductor: "Bharat Urban Bank", tan: "DMTB20412C", sec: "194A (FD Interest)", q: "Q3", paid: 65000, tax: 6500, status: "Matched" },
  { deductor: "Demo Corp Equity", tan: "DMTC30819F", sec: "194 (Dividend)", q: "Q2", paid: 14200, tax: 1420, status: "Mismatch" },
  { deductor: "Self-Assessment / Advance", tan: "Challan 280", sec: "Advance Tax", q: "Q1–Q4", paid: 20000, tax: 20000, status: "Matched" },
];

export default function TDSPage() {
  const { draft, updateDraft } = useTax();
  const totalCredits = draft.tds + draft.tcs + draft.advance_tax_paid;

  return (
    <div className="space-y-6">
      <PageHeader title="TDS & TCS Reconciliation" badge="Form 16 / 16A / 26AS" subtitle="Reconcile tax deducted/collected at source and advance tax challans against your computation" />
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <StatCard label="TDS Claimed" value={formatINR(draft.tds)} />
        <StatCard label="TCS + Advance Tax" value={formatINR(draft.tcs + draft.advance_tax_paid)} />
        <StatCard label="Total Tax Credits" value={formatINR(totalCredits)} tone="emerald" />
      </div>
      <div className="tl-card p-5 grid grid-cols-1 gap-4 md:grid-cols-3">
        <NumberField label="Total TDS" value={draft.tds} onChange={(v) => updateDraft({ tds: v })} />
        <NumberField label="Total TCS" value={draft.tcs} onChange={(v) => updateDraft({ tcs: v })} />
        <NumberField label="Advance Tax Paid" value={draft.advance_tax_paid} onChange={(v) => updateDraft({ advance_tax_paid: v })} />
      </div>
      <div className="tl-card overflow-x-auto">
        <table className="w-full text-sm">
          <thead><tr className="border-b border-[var(--border)] bg-[var(--surface-muted)] text-left text-xs text-slate-500"><th className="px-4 py-3">Deductor / Source</th><th className="px-4 py-3">Demo TAN</th><th className="px-4 py-3">Section</th><th className="px-4 py-3">Quarter</th><th className="px-4 py-3 text-right">Amount Paid</th><th className="px-4 py-3 text-right">Tax Credit</th><th className="px-4 py-3">Status</th></tr></thead>
          <tbody className="divide-y divide-[var(--border)] tabular-nums">
            {SAMPLE_CREDITS.map((r, i) => (
              <tr key={i}><td className="px-4 py-3 font-medium">{r.deductor}</td><td className="px-4 py-3 font-mono text-xs">{r.tan}</td><td className="px-4 py-3 text-xs">{r.sec}</td><td className="px-4 py-3 text-xs">{r.q}</td><td className="px-4 py-3 text-right">{formatINR(r.paid)}</td><td className="px-4 py-3 text-right font-semibold">{formatINR(r.tax)}</td><td className="px-4 py-3"><span className={`rounded-full px-2.5 py-0.5 text-[11px] font-semibold ${r.status === "Matched" ? "bg-emerald-50 text-emerald-700 dark:bg-emerald-950/60 dark:text-emerald-300" : "bg-amber-50 text-amber-700 dark:bg-amber-950/60 dark:text-amber-300"}`}>{r.status}</span></td></tr>
            ))}
          </tbody>
        </table>
      </div>
      <Notice>Synthetic demo ledger. Always verify TDS/TCS entries against Form 26AS on incometax.gov.in before filing.</Notice>
    </div>
  );
}