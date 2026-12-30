"use client";

import React, { useEffect, useState } from "react";
import { Bar, BarChart, CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { apiFetch } from "@/lib/api";
import { formatINR } from "@/lib/format";
import { Notice, NumberField, PageHeader, StatCard } from "@/components/ui";
import { useTax } from "@/components/TaxContext";

export default function ComparePage() {
  const { draft, updateDraft, toApiPayload, taxYearId } = useTax();
  const [comp, setComp] = useState<any>(null);
  const [curve, setCurve] = useState<any[]>([]);

  useEffect(() => {
    const payload = toApiPayload({ tax_year_id: taxYearId });
    apiFetch("/api/tax/compare", { method: "POST", body: JSON.stringify(payload) }).then(setComp).catch(() => {});
    apiFetch("/api/tax/simulate-breakeven", { method: "POST", body: JSON.stringify(payload) }).then((d) => setCurve(d.curve || [])).catch(() => {});
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [taxYearId, draft.gross_salary, draft.sec_80c, draft.sec_80ccd_1b, draft.sec_80d_self, draft.sec_80d_parents, draft.other_income]);

  const rows = comp
    ? [
        ["Gross Total Income", comp.new_regime.gross_total_income, comp.old_regime.gross_total_income],
        ["Standard Deduction", comp.new_regime.standard_deduction, comp.old_regime.standard_deduction],
        ["Eligible Deductions", comp.new_regime.deductions_allowed, comp.old_regime.deductions_allowed],
        ["Net Taxable Income", comp.new_regime.net_taxable_income_rounded, comp.old_regime.net_taxable_income_rounded],
        ["Normal Slab Tax", comp.new_regime.normal_slab_tax, comp.old_regime.normal_slab_tax],
        ["Special-Rate Tax", comp.new_regime.special_rate_tax, comp.old_regime.special_rate_tax],
        ["Rebate + Marginal Relief", Number(comp.new_regime.rebate_amount) + Number(comp.new_regime.marginal_relief_rebate), Number(comp.old_regime.rebate_amount)],
        ["Surcharge", comp.new_regime.surcharge_final, comp.old_regime.surcharge_final],
        ["Cess (4%)", comp.new_regime.cess_amount, comp.old_regime.cess_amount],
        ["Total Tax Liability", comp.new_regime.total_tax_liability, comp.old_regime.total_tax_liability],
      ]
    : [];

  return (
    <div className="space-y-6">
      <PageHeader title="Old vs New Regime Comparison" badge={comp ? `Winner: ${comp.recommended_regime.toUpperCase()}` : undefined} subtitle="Independent dual-regime computation, switching eligibility check, and break-even deduction curve" />
      {comp && <Notice kind="success"><strong>{comp.summary}</strong> — {comp.switching_note}</Notice>}
      <div className="grid grid-cols-1 gap-4 md:grid-cols-4">
        <NumberField label="Gross Annual Salary" value={draft.gross_salary} onChange={(v) => updateDraft({ gross_salary: v })} />
        <NumberField label="Sec 80C / 123" value={draft.sec_80c} onChange={(v) => updateDraft({ sec_80c: v })} />
        <NumberField label="Sec 80CCD(1B) NPS" value={draft.sec_80ccd_1b} onChange={(v) => updateDraft({ sec_80ccd_1b: v })} />
        <NumberField label="Sec 80D Health (Self)" value={draft.sec_80d_self} onChange={(v) => updateDraft({ sec_80d_self: v })} />
      </div>
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <StatCard label="New Regime Tax" value={comp ? formatINR(comp.new_regime.total_tax_liability) : "—"} sub={comp ? `Effective: ${comp.new_regime.effective_tax_rate_pct}%` : ""} tone={comp?.recommended_regime === "new" ? "emerald" : "default"} />
        <StatCard label="Old Regime Tax" value={comp ? formatINR(comp.old_regime.total_tax_liability) : "—"} sub={comp ? `Effective: ${comp.old_regime.effective_tax_rate_pct}%` : ""} tone={comp?.recommended_regime === "old" ? "emerald" : "default"} />
        <StatCard label="Break-Even Extra Deduction" value={comp ? formatINR(comp.breakeven_deduction_estimate) : "—"} sub="Additional Old-regime deduction to match New" />
      </div>
      <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
        <div className="tl-card p-5">
          <h2 className="text-sm font-bold mb-3">Side-by-Side Breakdown</h2>
          <table className="w-full text-sm">
            <thead><tr className="border-b border-[var(--border)] text-left text-xs text-slate-500"><th className="py-2">Component</th><th className="py-2 text-right">New Regime</th><th className="py-2 text-right">Old Regime</th></tr></thead>
            <tbody className="divide-y divide-[var(--border)] tabular-nums">
              {rows.map(([label, nv, ov]) => (
                <tr key={label as string} className={label === "Total Tax Liability" ? "font-bold bg-emerald-50/60 dark:bg-emerald-950/30" : ""}><td className="py-2">{label}</td><td className="py-2 text-right">{formatINR(nv)}</td><td className="py-2 text-right">{formatINR(ov)}</td></tr>
              ))}
            </tbody>
          </table>
        </div>
        <div className="tl-card p-5 space-y-6">
          <div>
            <h2 className="text-sm font-bold mb-2">Break-Even Deduction Curve</h2>
            <div className="h-56">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={curve}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.2)" />
                  <XAxis dataKey="extra_deduction" fontSize={11} tickFormatter={(v) => `₹${v / 100000}L`} />
                  <YAxis fontSize={11} tickFormatter={(v) => `₹${v / 1000}k`} />
                  <Tooltip formatter={(v: any) => formatINR(v)} /><Legend />
                  <Line type="monotone" dataKey="old_tax" stroke="#0F172A" strokeWidth={2.5} name="Old Regime" dot={false} />
                  <Line type="monotone" dataKey="new_tax" stroke="#059669" strokeWidth={2.5} name="New Regime" dot={false} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
          {comp && (
            <div className="h-44">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={[{ name: "Total Liability", New: Number(comp.new_regime.total_tax_liability), Old: Number(comp.old_regime.total_tax_liability) }]}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.2)" />
                  <XAxis dataKey="name" fontSize={12} /><YAxis fontSize={11} tickFormatter={(v) => `₹${v / 1000}k`} />
                  <Tooltip formatter={(v: any) => formatINR(v)} />
                  <Bar dataKey="New" fill="#059669" radius={[6, 6, 0, 0]} /><Bar dataKey="Old" fill="#334155" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}