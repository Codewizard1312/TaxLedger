"use client";

import React, { useEffect, useState } from "react";
import { apiFetch } from "@/lib/api";
import { formatINR } from "@/lib/format";
import { Notice, NumberField, PageHeader, StatCard } from "@/components/ui";
import { useTax } from "@/components/TaxContext";

export default function AdvanceTaxPage() {
  const { draft, updateDraft, toApiPayload, taxYearId } = useTax();
  const [res, setRes] = useState<any>(null);

  useEffect(() => {
    apiFetch("/api/tax/calculate", { method: "POST", body: JSON.stringify(toApiPayload({ tax_year_id: taxYearId })) }).then(setRes).catch(() => {});
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [taxYearId, draft.gross_salary, draft.tds, draft.advance_tax_paid, draft.regime]);

  const assessed = res ? Math.max(0, Number(res.total_tax_liability) - draft.tds - draft.tcs) : 0;
  const reqs = [
    { q: "Q1 — 15 June", pct: 15, cum: Math.round(assessed * 0.15) },
    { q: "Q2 — 15 September", pct: 45, cum: Math.round(assessed * 0.45) },
    { q: "Q3 — 15 December", pct: 75, cum: Math.round(assessed * 0.75) },
    { q: "Q4 — 15 March", pct: 100, cum: Math.round(assessed) },
  ];

  return (
    <div className="space-y-6">
      <PageHeader title="Advance Tax Calculator" badge="234B / 234C • Sec 424/425" subtitle="Quarterly instalment schedule (15% / 45% / 75% / 100%) and statutory interest estimation" />
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <StatCard label="Assessed Tax (Net of TDS/TCS)" value={formatINR(assessed)} />
        <StatCard label="Interest 234B / Sec 424" value={res ? formatINR(res.interest_234b) : "—"} tone={res && Number(res.interest_234b) > 0 ? "amber" : "emerald"} />
        <StatCard label="Interest 234C / Sec 425" value={res ? formatINR(res.interest_234c) : "—"} tone={res && Number(res.interest_234c) > 0 ? "amber" : "emerald"} />
      </div>
      <div className="tl-card p-5 grid grid-cols-1 gap-4 md:grid-cols-2">
        <NumberField label="Advance Tax Paid (Total)" value={draft.advance_tax_paid} onChange={(v) => updateDraft({ advance_tax_paid: v })} />
        <NumberField label="TDS Already Deducted" value={draft.tds} onChange={(v) => updateDraft({ tds: v })} />
      </div>
      <div className="tl-card overflow-x-auto">
        <table className="w-full text-sm">
          <thead><tr className="border-b border-[var(--border)] bg-[var(--surface-muted)] text-left text-xs text-slate-500"><th className="px-4 py-3">Instalment Due Date</th><th className="px-4 py-3 text-right">Cumulative %</th><th className="px-4 py-3 text-right">Required Amount</th></tr></thead>
          <tbody className="divide-y divide-[var(--border)] tabular-nums">
            {reqs.map((r) => (
              <tr key={r.q}><td className="px-4 py-3 font-semibold">{r.q}</td><td className="px-4 py-3 text-right">{r.pct}%</td><td className="px-4 py-3 text-right font-bold text-emerald-600">{formatINR(r.cum)}</td></tr>
            ))}
          </tbody>
        </table>
      </div>
      <Notice>Advance tax applies when net tax liability after TDS/TCS is ₹10,000 or more (resident senior citizens without business income are exempt).</Notice>
    </div>
  );
}