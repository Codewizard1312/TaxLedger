"use client";

import React, { useEffect, useState } from "react";
import { apiFetch } from "@/lib/api";
import { formatINR } from "@/lib/format";
import { Notice, PageHeader, StatCard } from "@/components/ui";
import { useTax } from "@/components/TaxContext";

export default function PlanningPage() {
  const { taxYearId } = useTax();
  const [salary, setSalary] = useState(1800000);
  const [npsEmp, setNpsEmp] = useState(100000);
  const [ded80c, setDed80c] = useState(150000);
  const [ded80d, setDed80d] = useState(50000);
  const [freelance, setFreelance] = useState(0);
  const [comp, setComp] = useState<any>(null);

  useEffect(() => {
    apiFetch("/api/tax/compare", {
      method: "POST",
      body: JSON.stringify({
        tax_year_id: taxYearId, gross_salary: salary, business_income: freelance,
        deductions: { sec_80c: ded80c, sec_80ccd_2: npsEmp, sec_80d_self: ded80d },
      }),
    }).then(setComp).catch(() => {});
  }, [taxYearId, salary, npsEmp, ded80c, ded80d, freelance]);

  return (
    <div className="space-y-6">
      <PageHeader title="Tax Planning Simulator" badge="What-If Engine" subtitle="Model salary raises, employer NPS 80CCD(2), 80C/80D shifts & freelance income in real time" />
      <Notice>Scenario simulations are planning estimates based on current assumptions — not guaranteed tax savings or official return filings.</Notice>
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <StatCard label="New Regime Estimate" value={comp ? formatINR(comp.new_regime.total_tax_liability) : "—"} tone={comp?.recommended_regime === "new" ? "emerald" : "default"} />
        <StatCard label="Old Regime Estimate" value={comp ? formatINR(comp.old_regime.total_tax_liability) : "—"} tone={comp?.recommended_regime === "old" ? "emerald" : "default"} />
        <StatCard label="Estimated Regime Savings" value={comp ? formatINR(comp.savings_amount) : "—"} tone="emerald" sub={comp ? `Prefer ${comp.recommended_regime.toUpperCase()} Regime` : ""} />
      </div>
      <div className="tl-card p-6 space-y-5">
        {[
          ["Annual Gross Salary", salary, setSalary, 500000, 6000000, 50000],
          ["Employer NPS (80CCD(2) — Both Regimes)", npsEmp, setNpsEmp, 0, 500000, 10000],
          ["Sec 80C / 123 Investments", ded80c, setDed80c, 0, 150000, 10000],
          ["Sec 80D Health Insurance", ded80d, setDed80d, 0, 100000, 5000],
          ["Additional Freelance Profit", freelance, setFreelance, 0, 2500000, 25000],
        ].map(([label, val, setter, min, max, step]: any) => (
          <div key={label}>
            <div className="flex justify-between text-xs font-semibold mb-1.5"><span>{label}</span><span className="tabular-nums text-emerald-600">{formatINR(val)}</span></div>
            <input type="range" min={min} max={max} step={step} value={val} onChange={(e) => setter(Number(e.target.value))} className="w-full accent-emerald-600" />
          </div>
        ))}
      </div>
    </div>
  );
}