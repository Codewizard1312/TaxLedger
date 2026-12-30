"use client";

import React, { useEffect, useState } from "react";
import { CheckCircle2, ExternalLink, XCircle } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { Notice, NumberField, PageHeader } from "@/components/ui";
import { useTax } from "@/components/TaxContext";

export default function ITREligibilityPage() {
  const { taxYearId, draft } = useTax();
  const [income, setIncome] = useState(draft.gross_salary);
  const [props, setProps] = useState(1);
  const [hasBiz, setHasBiz] = useState(false);
  const [presumptive, setPresumptive] = useState(false);
  const [hasCg, setHasCg] = useState(false);
  const [ltcgOnly, setLtcgOnly] = useState(false);
  const [foreign, setForeign] = useState(false);
  const [director, setDirector] = useState(false);
  const [unlisted, setUnlisted] = useState(false);
  const [res, setRes] = useState<any>(null);

  useEffect(() => {
    apiFetch("/api/itr/eligibility", {
      method: "POST",
      body: JSON.stringify({
        tax_year_id: taxYearId, total_income: income, house_property_count: props,
        has_business_income: hasBiz, opted_presumptive: presumptive,
        presumptive_scheme: presumptive ? "44ADA" : "none",
        has_capital_gains: hasCg, ltcg_112a_only_under_125k: ltcgOnly,
        has_foreign_assets: foreign, is_director: director, holds_unlisted_equity: unlisted,
      }),
    }).then(setRes).catch(() => {});
  }, [taxYearId, income, props, hasBiz, presumptive, hasCg, ltcgOnly, foreign, director, unlisted]);

  return (
    <div className="space-y-6">
      <PageHeader title="ITR Form Selection Engine" badge={res ? `Recommended: ${res.recommended_form}` : undefined} subtitle="Determine eligible forms (ITR-1 Sahaj, ITR-2, ITR-3, ITR-4 Sugam) and TY 2026–27 schema availability" />
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <div className="tl-card p-5 space-y-4 lg:col-span-5">
          <NumberField label="Total Annual Income" value={income} onChange={setIncome} />
          <NumberField label="House Property Count" prefix="" step={1} value={props} onChange={setProps} />
          <div className="space-y-2 pt-2">
            {[
              ["Business / Professional Income", hasBiz, setHasBiz],
              ["Opted Presumptive (44AD / 44ADA / Sec 58)", presumptive, setPresumptive],
              ["Has Capital Gains", hasCg, setHasCg],
              ["Only LTCG 112A ≤ ₹1.25L", ltcgOnly, setLtcgOnly],
              ["Foreign Assets / Income", foreign, setForeign],
              ["Director in a Company", director, setDirector],
              ["Holds Unlisted Equity Shares", unlisted, setUnlisted],
            ].map(([label, val, setter]: any) => (
              <label key={label} className="flex items-center gap-2.5 text-sm">
                <input type="checkbox" checked={val} onChange={(e) => setter(e.target.checked)} className="h-4 w-4 accent-emerald-600" />
                {label}
              </label>
            ))}
          </div>
        </div>
        <div className="space-y-4 lg:col-span-7">
          {res && (
            <>
              <div className="tl-card p-6 border-emerald-500/40 bg-emerald-50/40 dark:bg-emerald-950/20">
                <div className="text-xs font-semibold uppercase tracking-wider text-emerald-700 dark:text-emerald-400">Recommended Return Form</div>
                <div className="mt-1 text-3xl font-black text-slate-900 dark:text-white">{res.recommended_form}</div>
                <div className="mt-2 text-xs font-semibold text-amber-700 dark:text-amber-300">{res.export_label}</div>
                <ul className="mt-3 list-disc pl-5 text-xs space-y-1 text-slate-700 dark:text-slate-300">
                  {res.reasons.map((r: string, i: number) => <li key={i}>{r}</li>)}
                </ul>
                <a href={res.portal_url} target="_blank" rel="noreferrer" className="mt-4 inline-flex items-center gap-1.5 text-xs font-semibold text-emerald-700 dark:text-emerald-400 hover:underline">
                  Official Income Tax Portal <ExternalLink className="h-3.5 w-3.5" />
                </a>
              </div>
              <div className="tl-card p-5 space-y-2">
                <h2 className="text-sm font-bold mb-2">Form Eligibility Matrix</h2>
                <div className="flex flex-wrap gap-2">
                  {res.eligible_forms.map((f: string) => <span key={f} className="inline-flex items-center gap-1 rounded-full bg-emerald-50 px-3 py-1 text-xs font-semibold text-emerald-700 dark:bg-emerald-950/60 dark:text-emerald-300"><CheckCircle2 className="h-3.5 w-3.5" /> {f} Eligible</span>)}
                </div>
                {Object.entries(res.disqualified_forms || {}).map(([f, reason]: any) => (
                  <div key={f} className="flex items-start gap-2 text-xs text-slate-600 dark:text-slate-400 pt-1"><XCircle className="h-4 w-4 text-rose-500 shrink-0 mt-0.5" /><span><strong>{f}:</strong> {reason}</span></div>
                ))}
              </div>
              <Notice>Extensible modules (currently disabled until full schedules are validated): ITR-5 (Firms/LLPs), ITR-6 (Companies), ITR-7 (Trusts).</Notice>
            </>
          )}
        </div>
      </div>
    </div>
  );
}