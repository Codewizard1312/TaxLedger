"use client";

import React, { useEffect, useState } from "react";
import { Download, RefreshCw } from "lucide-react";
import { apiFetch, downloadBlob } from "@/lib/api";
import { formatINR } from "@/lib/format";
import { Notice, NumberField, PageHeader, StatCard } from "@/components/ui";
import { useTax } from "@/components/TaxContext";

export default function BasicCalculatorPage() {
  const { draft, updateDraft, toApiPayload, taxYearId } = useTax();
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState("");

  const compute = async () => {
    setLoading(true);
    setErr("");
    try {
      const res = await apiFetch("/api/tax/calculate", { method: "POST", body: JSON.stringify(toApiPayload({ tax_year_id: taxYearId })) });
      setResult(res);
    } catch (e: any) {
      setErr(e.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    const t = setTimeout(compute, 150);
    return () => clearTimeout(t);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [taxYearId, draft.regime, draft.gross_salary, draft.other_income, draft.stcg_111a, draft.ltcg_112a, draft.sec_80c, draft.sec_80d_self, draft.age, draft.residential_status]);

  return (
    <div className="space-y-6">
      <PageHeader
        title="Basic Income Tax Calculator"
        badge="Decimal Engine"
        subtitle="Progressive slab taxation, standard deduction, Sec 87A / 156 rebate, marginal relief & statutory rounding"
        actions={<button onClick={() => downloadBlob("/api/reports/computation-pdf", toApiPayload({ tax_year_id: taxYearId }), `taxledger-${taxYearId}.pdf`)} className="tl-btn-primary"><Download className="h-4 w-4" /> Export PDF</button>}
      />
      {err && <Notice kind="warn">{err}</Notice>}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <div className="tl-card p-5 space-y-4 lg:col-span-5">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-bold">Income & Profile</h2>
            <button onClick={compute} className="text-xs font-semibold text-emerald-600 inline-flex items-center gap-1"><RefreshCw className={`h-3.5 w-3.5 ${loading ? "animate-spin" : ""}`} /> Recompute</button>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <label className="block"><span className="mb-1.5 block text-xs font-medium">Tax Regime</span><select className="tl-input" value={draft.regime} onChange={(e) => updateDraft({ regime: e.target.value as any })}><option value="new">New Regime (Default)</option><option value="old">Old Regime (Deductions)</option></select></label>
            <label className="block"><span className="mb-1.5 block text-xs font-medium">Residential Status</span><select className="tl-input" value={draft.residential_status} onChange={(e) => updateDraft({ residential_status: e.target.value as any })}><option value="resident">Resident</option><option value="rnor">RNOR</option><option value="nri">Non-Resident (NRI)</option></select></label>
          </div>
          <NumberField label="Age (Years)" prefix="" step={1} value={draft.age} onChange={(v) => updateDraft({ age: v })} hint="60+ Senior • 80+ Super Senior" />
          <NumberField label="Gross Annual Salary" value={draft.gross_salary} onChange={(v) => updateDraft({ gross_salary: v })} hint="₹12.75L = ₹0 tax (TY 26–27)" />
          <NumberField label="Other Income (Interest / Dividends)" value={draft.other_income} onChange={(v) => updateDraft({ other_income: v })} />
          <div className="grid grid-cols-2 gap-3">
            <NumberField label="STCG (Sec 111A / 196)" value={draft.stcg_111a} onChange={(v) => updateDraft({ stcg_111a: v })} />
            <NumberField label="LTCG (Sec 112A / 198)" value={draft.ltcg_112a} onChange={(v) => updateDraft({ ltcg_112a: v })} />
          </div>
          {draft.regime === "old" && (
            <div className="grid grid-cols-2 gap-3 pt-2 border-t border-[var(--border)]">
              <NumberField label="Sec 80C / 123" value={draft.sec_80c} onChange={(v) => updateDraft({ sec_80c: v })} hint="Cap ₹1.5L" />
              <NumberField label="Sec 80D / 126" value={draft.sec_80d_self} onChange={(v) => updateDraft({ sec_80d_self: v })} />
            </div>
          )}
          <div className="pt-2 flex flex-wrap gap-2">
            {[
              { label: "₹12.75L Zero-Tax", sal: 1275000 },
              { label: "₹12.85L Marginal Relief", sal: 1285000 },
              { label: "₹25L Salaried", sal: 2500000 },
              { label: "₹51L Surcharge", sal: 5100000 },
            ].map((p) => (
              <button key={p.label} onClick={() => updateDraft({ gross_salary: p.sal, stcg_111a: 0, ltcg_112a: 0, other_income: 0 })} className="rounded-lg border border-[var(--border)] bg-[var(--surface-muted)] px-2.5 py-1 text-[11px] font-medium hover:border-emerald-500">{p.label}</button>
            ))}
          </div>
        </div>
        <div className="space-y-5 lg:col-span-7">
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
            <StatCard label="Total Tax Liability" value={result ? formatINR(result.total_tax_liability) : "—"} sub={result ? `Effective rate: ${result.effective_tax_rate_pct}%` : ""} tone={result && Number(result.total_tax_liability) === 0 ? "emerald" : "default"} />
            <StatCard label="Net Taxable Income" value={result ? formatINR(result.net_taxable_income_rounded) : "—"} sub={result ? `Std. Ded: ${formatINR(result.standard_deduction)}` : ""} />
            <StatCard label="Rebate & Relief" value={result ? formatINR(Number(result.rebate_amount) + Number(result.marginal_relief_rebate)) : "—"} sub={result ? `Cess (4%): ${formatINR(result.cess_amount)}` : ""} tone="emerald" />
          </div>
          {result && (
            <div className="tl-card p-5">
              <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
                <h2 className="text-sm font-bold">Progressive Slab Breakdown ({result.regime_section})</h2>
                <span className="text-[11px] text-slate-500">{result.legislation} • Verified {result.verification_date}</span>
              </div>
              <table className="w-full text-sm">
                <thead><tr className="border-b border-[var(--border)] text-left text-xs text-slate-500"><th className="py-2">Income Slab</th><th className="py-2 text-right">Rate</th><th className="py-2 text-right">Taxable Amount</th><th className="py-2 text-right">Slab Tax</th></tr></thead>
                <tbody className="divide-y divide-[var(--border)] tabular-nums">
                  {result.slab_breakdown.map((s: any, idx: number) => (
                    <tr key={idx}><td className="py-2 font-medium">{s.label}</td><td className="py-2 text-right">{Number(s.rate_pct)}%</td><td className="py-2 text-right">{formatINR(s.taxable_amount)}</td><td className="py-2 text-right font-semibold">{formatINR(s.tax)}</td></tr>
                  ))}
                </tbody>
              </table>
              {Number(result.special_rate_tax) > 0 && (
                <div className="mt-3 flex justify-between rounded-lg bg-slate-50 dark:bg-slate-800/50 px-3 py-2 text-xs"><span>Special-Rate Tax (Capital Gains / VDA — excluded from rebate)</span><span className="font-bold tabular-nums">{formatINR(result.special_rate_tax)}</span></div>
              )}
              {result.warnings?.length > 0 && <div className="mt-3 space-y-1.5">{result.warnings.map((w: string, i: number) => <Notice key={i} kind="warn">{w}</Notice>)}</div>}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}