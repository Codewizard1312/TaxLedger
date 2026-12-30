"use client";

import React from "react";
import Link from "next/link";
import { formatINR } from "@/lib/format";
import { Notice, NumberField, PageHeader, StatCard } from "@/components/ui";
import { useTax } from "@/components/TaxContext";

export default function DeductionsPage() {
  const { draft, updateDraft } = useTax();
  const oldTotal = Math.min(150000, draft.sec_80c) + Math.min(50000, draft.sec_80ccd_1b) + draft.sec_80ccd_2 + Math.min(50000, draft.sec_80d_self) + Math.min(50000, draft.sec_80d_parents) + draft.sec_80e + draft.sec_80g + Math.min(draft.age >= 60 ? 50000 : 10000, draft.sec_80tta);
  const newTotal = draft.sec_80ccd_2;

  return (
    <div className="space-y-6">
      <PageHeader title="Deductions & Exemptions" badge="1961 ↔ 2025 Mapped" subtitle="Statutory caps, duplicate-claim protection (80TTA vs 80TTB), and Old vs New regime eligibility" actions={<Link href="/compare" className="tl-btn-primary">Compare Regime Impact →</Link>} />
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <StatCard label="Eligible in Old Regime" value={formatINR(oldTotal)} tone="emerald" sub="Subject to individual section caps" />
        <StatCard label="Eligible in New Regime" value={formatINR(newTotal)} sub="Only Employer NPS 80CCD(2) / Sec 124" />
      </div>
      <div className="tl-card p-6 grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
        <NumberField label="80C / Sec 123 (PPF, ELSS, LIC)" value={draft.sec_80c} onChange={(v) => updateDraft({ sec_80c: v })} hint="Cap ₹1,50,000" />
        <NumberField label="80CCD(1B) / Sec 124 (Self NPS)" value={draft.sec_80ccd_1b} onChange={(v) => updateDraft({ sec_80ccd_1b: v })} hint="Cap ₹50,000" />
        <NumberField label="80CCD(2) / Sec 124 (Employer NPS)" value={draft.sec_80ccd_2} onChange={(v) => updateDraft({ sec_80ccd_2: v })} hint="Allowed in BOTH regimes" />
        <NumberField label="80D / Sec 126 (Self Health)" value={draft.sec_80d_self} onChange={(v) => updateDraft({ sec_80d_self: v })} hint="₹25k / ₹50k senior" />
        <NumberField label="80D / Sec 126 (Parents)" value={draft.sec_80d_parents} onChange={(v) => updateDraft({ sec_80d_parents: v })} hint="₹25k / ₹50k senior" />
        <NumberField label="80E / Sec 129 (Education Loan)" value={draft.sec_80e} onChange={(v) => updateDraft({ sec_80e: v })} hint="Interest only" />
        <NumberField label="80G / Sec 133 (Donations)" value={draft.sec_80g} onChange={(v) => updateDraft({ sec_80g: v })} />
        <NumberField label="80TTA / 80TTB / Sec 153 (Interest)" value={draft.sec_80tta} onChange={(v) => updateDraft({ sec_80tta: v })} hint="No duplicate claim" />
      </div>
      <Notice>Our engine automatically caps 80C/80CCC/80CCD(1) combined at ₹1.5L, prevents simultaneous 80TTA + 80TTB claims for resident seniors, and blocks 80GG alongside HRA.</Notice>
    </div>
  );
}