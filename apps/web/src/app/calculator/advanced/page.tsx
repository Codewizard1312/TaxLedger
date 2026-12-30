"use client";

import React, { useEffect, useState } from "react";
import { Download } from "lucide-react";
import { apiFetch, downloadBlob } from "@/lib/api";
import { formatINR } from "@/lib/format";
import { Notice, NumberField, PageHeader, StatCard } from "@/components/ui";
import { useTax } from "@/components/TaxContext";

export default function AdvancedCalculatorPage() {
  const { draft, updateDraft, toApiPayload, taxYearId } = useTax();
  const [res, setRes] = useState<any>(null);
  const [returnDelay, setReturnDelay] = useState(0);
  const [isBelated, setIsBelated] = useState(false);

  useEffect(() => {
    const payload = toApiPayload({ tax_year_id: taxYearId });
    payload.payments = { ...payload.payments, return_delay_months: returnDelay, is_belated: isBelated };
    apiFetch("/api/tax/calculate", { method: "POST", body: JSON.stringify(payload) }).then(setRes).catch(() => {});
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [taxYearId, draft, returnDelay, isBelated]);

  return (
    <div className="space-y-6">
      <PageHeader
        title="Advanced Income Tax Calculator"
        badge="Full Audit Trace"
        subtitle="Multi-head aggregation, special-rate income, deductions, surcharge, marginal relief, interest 234A/B/C/F (423–428), and credits"
        actions={<button onClick={() => downloadBlob("/api/reports/computation-xlsx", toApiPayload({ tax_year_id: taxYearId }), `taxledger-${taxYearId}.xlsx`)} className="tl-btn-primary"><Download className="h-4 w-4" /> Export Excel</button>}
      />
      <div className="grid grid-cols-1 gap-5 lg:grid-cols-3">
        <div className="tl-card p-5 space-y-3">
          <h2 className="text-sm font-bold">Income Heads</h2>
          <NumberField label="Gross Salary" value={draft.gross_salary} onChange={(v) => updateDraft({ gross_salary: v })} />
          <NumberField label="House Property Income" value={draft.house_property_income} onChange={(v) => updateDraft({ house_property_income: v })} />
          <NumberField label="Business / Professional" value={draft.business_income} onChange={(v) => updateDraft({ business_income: v })} />
          <NumberField label="STCG 111A / 196 (20%)" value={draft.stcg_111a} onChange={(v) => updateDraft({ stcg_111a: v })} />
          <NumberField label="LTCG 112A / 198 (12.5%)" value={draft.ltcg_112a} onChange={(v) => updateDraft({ ltcg_112a: v })} />
          <NumberField label="LTCG 112 / 197 (12.5%)" value={draft.ltcg_112} onChange={(v) => updateDraft({ ltcg_112: v })} />
          <NumberField label="VDA / Crypto (30%)" value={draft.vda_income} onChange={(v) => updateDraft({ vda_income: v })} />
          <NumberField label="Other Sources (Normal)" value={draft.other_income} onChange={(v) => updateDraft({ other_income: v })} />
        </div>
        <div className="tl-card p-5 space-y-3">
          <h2 className="text-sm font-bold">Deductions & Credits</h2>
          <label className="block"><span className="mb-1.5 block text-xs font-medium">Regime</span><select className="tl-input" value={draft.regime} onChange={(e) => updateDraft({ regime: e.target.value as any })}><option value="new">New Regime</option><option value="old">Old Regime</option></select></label>
          <NumberField label="Sec 80C / 123" value={draft.sec_80c} onChange={(v) => updateDraft({ sec_80c: v })} />
          <NumberField label="Sec 80CCD(1B) NPS" value={draft.sec_80ccd_1b} onChange={(v) => updateDraft({ sec_80ccd_1b: v })} />
          <NumberField label="Employer NPS 80CCD(2)" value={draft.sec_80ccd_2} onChange={(v) => updateDraft({ sec_80ccd_2: v })} hint="Both regimes" />
          <NumberField label="Sec 80D Health (Self)" value={draft.sec_80d_self} onChange={(v) => updateDraft({ sec_80d_self: v })} />
          <NumberField label="TDS Credits" value={draft.tds} onChange={(v) => updateDraft({ tds: v })} />
          <NumberField label="Advance Tax Paid" value={draft.advance_tax_paid} onChange={(v) => updateDraft({ advance_tax_paid: v })} />
          <div className="grid grid-cols-2 gap-3 pt-1">
            <NumberField label="Delay (Months)" prefix="" step={1} value={returnDelay} onChange={setReturnDelay} />
            <label className="flex items-center gap-2 pt-5 text-xs font-medium"><input type="checkbox" checked={isBelated} onChange={(e) => setIsBelated(e.target.checked)} className="h-4 w-4 accent-emerald-600" /> Belated Return</label>
          </div>
        </div>
        <div className="space-y-4">
          <StatCard label="Gross Total Income" value={res ? formatINR(res.gross_total_income) : "—"} sub={res ? `Allowed Deductions: ${formatINR(res.deductions_allowed)}` : ""} />
          <StatCard label="Tax + Interest & Fees" value={res ? formatINR(Number(res.total_tax_liability) + Number(res.total_interest_and_fees)) : "—"} sub={res ? `Surcharge: ${formatINR(res.surcharge_final)} • 234A–F: ${formatINR(res.total_interest_and_fees)}` : ""} />
          <StatCard label={res && Number(res.estimated_refund) > 0 ? "Estimated Refund" : "Net Tax Payable"} value={res ? formatINR(Number(res.estimated_refund) > 0 ? res.estimated_refund : res.net_tax_payable) : "—"} sub={res ? `Credits: ${formatINR(res.total_credits)}` : ""} tone={res && Number(res.estimated_refund) > 0 ? "emerald" : "amber"} />
          {res?.source_url && <Notice>Source: <a href={res.source_url} target="_blank" rel="noreferrer" className="underline text-emerald-700 dark:text-emerald-400">{res.source_url}</a> • {res.legislation_version}</Notice>}
        </div>
      </div>
      {res && (
        <div className="tl-card p-5 overflow-x-auto">
          <h2 className="text-sm font-bold mb-3">Deterministic Step-by-Step Calculation Trace</h2>
          <table className="w-full text-xs sm:text-sm">
            <thead><tr className="border-b border-[var(--border)] text-left text-xs text-slate-500"><th className="py-2 pr-3">#</th><th className="py-2 pr-3">Stage</th><th className="py-2 pr-3">Description</th><th className="py-2 pr-3">Section</th><th className="py-2 text-right">Amount</th></tr></thead>
            <tbody className="divide-y divide-[var(--border)] tabular-nums">
              {res.trace.map((t: any) => (
                <tr key={t.step}><td className="py-2 pr-3 text-slate-400">{t.step}</td><td className="py-2 pr-3 font-semibold">{t.stage}</td><td className="py-2 pr-3">{t.description}</td><td className="py-2 pr-3"><span className="rounded bg-slate-100 dark:bg-slate-800 px-1.5 py-0.5 text-[11px] font-medium">{t.section_ref}</span></td><td className={`py-2 text-right font-semibold ${Number(t.amount) < 0 ? "text-emerald-600" : ""}`}>{formatINR(t.amount)}</td></tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}