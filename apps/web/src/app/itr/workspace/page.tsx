"use client";

import React, { useState } from "react";
import { CheckCircle2, ChevronLeft, ChevronRight, Download, ExternalLink } from "lucide-react";
import { downloadBlob } from "@/lib/api";
import { formatINR } from "@/lib/format";
import { Notice, PageHeader } from "@/components/ui";
import { useTax } from "@/components/TaxContext";

const STEPS = [
  "1. Taxpayer Information", "2. Filing Information", "3. Salary Details", "4. House Property",
  "5. Business Income", "6. Capital Gains", "7. Other Income", "8. Loss Adjustments",
  "9. Deductions", "10. Tax Computation", "11. Tax Payments", "12. Bank Details (Demo)",
  "13. Disclosures", "14. Cross-Field Validation", "15. Review & Approval", "16. Worksheet Export",
];

export default function ITRWorkspacePage() {
  const { draft, taxYearId, toApiPayload } = useTax();
  const [step, setStep] = useState(0);
  const [done, setDone] = useState<number[]>([0, 1, 2, 8, 9]);
  const pct = Math.round(((done.length) / STEPS.length) * 100);

  const toggleDone = (i: number) => setDone((p) => (p.includes(i) ? p.filter((x) => x !== i) : [...p, i]));

  return (
    <div className="space-y-6">
      <PageHeader
        title="ITR Preparation Workspace"
        badge={`${pct}% Complete`}
        subtitle={`16-step guided return preparation workflow for ${taxYearId} • Auto-saved locally in demo mode`}
        actions={
          <button onClick={() => downloadBlob("/api/reports/computation-pdf", toApiPayload({ tax_year_id: taxYearId }), `taxledger-worksheet-${taxYearId}.pdf`)} className="tl-btn-primary">
            <Download className="h-4 w-4" /> Export Worksheet PDF
          </button>
        }
      />

      <div className="tl-card p-4">
        <div className="flex justify-between text-xs font-semibold mb-2">
          <span>Preparation Progress ({done.length}/{STEPS.length} schedules verified)</span>
          <span className="text-emerald-600">{pct}%</span>
        </div>
        <div className="h-2.5 w-full rounded-full bg-slate-100 dark:bg-slate-800 overflow-hidden">
          <div className="h-full bg-emerald-600 transition-all" style={{ width: `${pct}%` }} />
        </div>
      </div>

      <div className="grid grid-cols-1 gap-5 lg:grid-cols-12">
        <div className="tl-card p-3 space-y-1 lg:col-span-4 max-h-[540px] overflow-y-auto">
          {STEPS.map((label, i) => (
            <button key={label} onClick={() => setStep(i)} className={`flex w-full items-center justify-between rounded-lg px-3 py-2 text-left text-xs font-medium transition ${step === i ? "bg-emerald-600 text-white" : "hover:bg-slate-100 dark:hover:bg-slate-800"}`}>
              <span>{label}</span>
              {done.includes(i) && <CheckCircle2 className={`h-4 w-4 ${step === i ? "text-white" : "text-emerald-500"}`} />}
            </button>
          ))}
        </div>

        <div className="tl-card p-6 flex flex-col justify-between lg:col-span-8 space-y-5">
          <div className="space-y-4">
            <h2 className="text-lg font-bold">{STEPS[step]}</h2>
            <p className="text-sm text-slate-600 dark:text-slate-400">
              Current draft snapshot synchronized across TaxLedger modules: Gross Salary <strong>{formatINR(draft.gross_salary)}</strong>, Regime <strong>{draft.regime.toUpperCase()}</strong>, TDS <strong>{formatINR(draft.tds)}</strong>, 80C <strong>{formatINR(draft.sec_80c)}</strong>, Capital Gains (111A/112A) <strong>{formatINR(draft.stcg_111a + draft.ltcg_112a)}</strong>.
            </p>
            {step === 11 && <Notice kind="warn">Public demo mode does NOT collect real bank account numbers or IFSC codes.</Notice>}
            {step === 15 && (
              <Notice kind="warn">
                Official filing automation (login/CAPTCHA/OTP/e-verification) is permanently disabled. Export as an <strong>Internal Preparation Worksheet</strong> and verify directly on{" "}
                <a href="https://www.incometax.gov.in/" target="_blank" rel="noreferrer" className="underline inline-flex items-center gap-0.5">incometax.gov.in <ExternalLink className="h-3 w-3" /></a>.
              </Notice>
            )}
            <label className="inline-flex items-center gap-2 text-xs font-semibold">
              <input type="checkbox" checked={done.includes(step)} onChange={() => toggleDone(step)} className="h-4 w-4 accent-emerald-600" />
              Mark schedule as reviewed & validated
            </label>
          </div>
          <div className="flex items-center justify-between border-t border-[var(--border)] pt-4">
            <button disabled={step === 0} onClick={() => setStep(step - 1)} className="tl-btn-secondary disabled:opacity-40"><ChevronLeft className="h-4 w-4" /> Previous</button>
            <button disabled={step === STEPS.length - 1} onClick={() => setStep(step + 1)} className="tl-btn-primary disabled:opacity-40">Next Step <ChevronRight className="h-4 w-4" /></button>
          </div>
        </div>
      </div>
    </div>
  );
}