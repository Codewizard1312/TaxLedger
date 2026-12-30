"use client";

import React, { useState } from "react";
import { formatINR } from "@/lib/format";
import { Notice, NumberField, PageHeader, StatCard } from "@/components/ui";
import { useTax } from "@/components/TaxContext";

export default function HousePropertyPage() {
  const { draft, updateDraft } = useTax();
  const [type, setType] = useState<"self_occupied" | "let_out" | "deemed_let_out">("self_occupied");
  const [rent, setRent] = useState(0);
  const [muni, setMuni] = useState(0);
  const [interest, setInterest] = useState(180000);
  const [share, setShare] = useState(100);

  const shareFrac = Math.min(100, Math.max(0, share)) / 100;
  const nav = type === "self_occupied" ? 0 : Math.max(0, (rent - muni) * shareFrac);
  const std30 = Math.round(nav * 0.3);
  const rawNet = type === "self_occupied" ? -Math.min(200000, interest * shareFrac) : nav - std30 - interest * shareFrac;
  const effNet = draft.regime === "new" && rawNet < 0 ? 0 : Math.max(-200000, rawNet);

  return (
    <div className="space-y-6">
      <PageHeader title="House Property Income" badge="Sec 24(b) / Sec 22" subtitle="Self-occupied, let-out & deemed let-out computation with joint ownership & loss set-off caps" actions={<button onClick={() => updateDraft({ house_property_income: effNet })} className="tl-btn-primary">Sync to Calculator</button>} />
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <StatCard label="Net Annual Value (NAV)" value={formatINR(nav)} />
        <StatCard label="30% Standard Deduction" value={formatINR(std30)} />
        <StatCard label="Taxable Income / (Loss)" value={formatINR(effNet)} tone={effNet < 0 ? "emerald" : "default"} sub={draft.regime === "new" && rawNet < 0 ? "Loss disallowed in New Regime" : "Capped at ₹2L loss set-off"} />
      </div>
      <div className="tl-card p-6 grid grid-cols-1 gap-4 md:grid-cols-2">
        <label className="block text-xs font-medium">Property Type<select className="tl-input mt-1" value={type} onChange={(e) => setType(e.target.value as any)}><option value="self_occupied">Self-Occupied</option><option value="let_out">Let-Out Property</option><option value="deemed_let_out">Deemed Let-Out</option></select></label>
        <NumberField label="Ownership Share (%)" prefix="" step={5} value={share} onChange={setShare} />
        <NumberField label="Annual Rental Income" value={rent} onChange={setRent} />
        <NumberField label="Municipal Taxes Paid" value={muni} onChange={setMuni} />
        <NumberField label="Home Loan Interest" value={interest} onChange={setInterest} hint="₹2L cap self-occupied (Old)" />
      </div>
      <Notice kind="warn">Under the New Tax Regime (Sec 115BAC / Sec 202), self-occupied home loan interest and house property loss set-off against other heads are not permitted.</Notice>
    </div>
  );
}