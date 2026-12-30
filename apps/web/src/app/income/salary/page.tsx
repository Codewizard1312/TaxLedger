"use client";

import React, { useState } from "react";
import { Plus, Trash2 } from "lucide-react";
import { formatINR } from "@/lib/format";
import { Notice, NumberField, PageHeader, StatCard } from "@/components/ui";
import { useTax } from "@/components/TaxContext";

interface Emp { name: string; basic: number; da: number; hra: number; rent: number; metro: boolean; bonus: number; pt: number; nps: number; tds: number; }

export default function SalaryPage() {
  const { draft, updateDraft, taxYearId } = useTax();
  const [emps, setEmps] = useState<Emp[]>([
    { name: "Apex InfoSystems Pvt Ltd", basic: 900000, da: 0, hra: 360000, rent: 300000, metro: true, bonus: 150000, pt: 2500, nps: 45000, tds: 145000 },
  ]);

  const gross = emps.reduce((s, e) => s + e.basic + e.da + e.hra + e.bonus, 0);
  const hraEx = emps.reduce((s, e) => {
    const base = e.basic + e.da;
    const ex = Math.max(0, Math.min(e.hra, e.rent - 0.1 * base, (e.metro ? 0.5 : 0.4) * base));
    return s + ex;
  }, 0);
  const stdDed = Math.min(gross, draft.regime === "new" ? 75000 : 50000);
  const pt = draft.regime === "old" ? emps.reduce((s, e) => s + Math.min(2500, e.pt), 0) : 0;
  const taxable = Math.max(0, gross - (draft.regime === "old" ? hraEx : 0) - stdDed - pt);

  const sync = () => updateDraft({
    gross_salary: gross,
    sec_80ccd_2: emps.reduce((s, e) => s + e.nps, 0),
    tds: emps.reduce((s, e) => s + e.tds, 0),
  });

  const upd = (i: number, patch: Partial<Emp>) => setEmps((p) => p.map((e, idx) => (idx === i ? { ...e, ...patch } : e)));

  return (
    <div className="space-y-6">
      <PageHeader title="Salary Income" badge={taxYearId} subtitle="Multiple employers, HRA exemption, professional tax, employer NPS & Form 16 reconciliation" actions={<><button onClick={() => setEmps([...emps, { name: `Employer ${emps.length + 1}`, basic: 400000, da: 0, hra: 120000, rent: 0, metro: false, bonus: 0, pt: 2400, nps: 0, tds: 20000 }])} className="tl-btn-secondary"><Plus className="h-4 w-4" /> Add Employer</button><button onClick={sync} className="tl-btn-primary">Sync to Calculator</button></>} />
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-4">
        <StatCard label="Gross Salary" value={formatINR(gross)} />
        <StatCard label="HRA Exemption (Old)" value={formatINR(draft.regime === "old" ? hraEx : 0)} sub={draft.regime === "new" ? "Not allowed in New Regime" : "Sec 10(13A) eq."} tone="emerald" />
        <StatCard label="Standard Deduction" value={formatINR(stdDed)} sub={draft.regime === "new" ? "Sec 16(ia) / Sec 19" : "Old Regime ₹50k"} />
        <StatCard label="Taxable Salary" value={formatINR(taxable)} tone="emerald" />
      </div>
      {emps.map((e, i) => (
        <div key={i} className="tl-card p-5 space-y-4">
          <div className="flex items-center justify-between gap-3">
            <input className="tl-input max-w-sm font-semibold" value={e.name} onChange={(ev) => upd(i, { name: ev.target.value })} />
            {emps.length > 1 && <button onClick={() => setEmps(emps.filter((_, idx) => idx !== i))} className="text-rose-500 p-1.5"><Trash2 className="h-4 w-4" /></button>}
          </div>
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
            <NumberField label="Basic Salary" value={e.basic} onChange={(v) => upd(i, { basic: v })} />
            <NumberField label="Dearness Allowance" value={e.da} onChange={(v) => upd(i, { da: v })} />
            <NumberField label="HRA Received" value={e.hra} onChange={(v) => upd(i, { hra: v })} />
            <NumberField label="Annual Rent Paid" value={e.rent} onChange={(v) => upd(i, { rent: v })} />
            <NumberField label="Bonus / Commission" value={e.bonus} onChange={(v) => upd(i, { bonus: v })} />
            <NumberField label="Professional Tax" value={e.pt} onChange={(v) => upd(i, { pt: v })} hint="Cap ₹2,500" />
            <NumberField label="Employer NPS (80CCD(2))" value={e.nps} onChange={(v) => upd(i, { nps: v })} />
            <NumberField label="Form 16 TDS" value={e.tds} onChange={(v) => upd(i, { tds: v })} />
          </div>
          <label className="inline-flex items-center gap-2 text-xs font-medium"><input type="checkbox" checked={e.metro} onChange={(ev) => upd(i, { metro: ev.target.checked })} className="h-4 w-4 accent-emerald-600" /> Metro city (50% HRA ceiling vs 40% non-metro)</label>
        </div>
      ))}
      <Notice>Standard deduction is ₹75,000 under the New Tax Regime (FY 2024–25 onwards / TY 2026–27 Sec 19) and ₹50,000 under the Old Regime.</Notice>
    </div>
  );
}