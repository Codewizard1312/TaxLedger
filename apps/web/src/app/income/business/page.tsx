"use client";

import React, { useState } from "react";
import { formatINR } from "@/lib/format";
import { Notice, NumberField, PageHeader, StatCard } from "@/components/ui";
import { useTax } from "@/components/TaxContext";

export default function BusinessPage() {
  const { updateDraft } = useTax();
  const [scheme, setScheme] = useState<"44AD" | "44ADA" | "regular">("44ADA");
  const [digital, setDigital] = useState(4200000);
  const [cash, setCash] = useState(120000);
  const [expenses, setExpenses] = useState(900000);

  const total = digital + cash;
  const digPct = total > 0 ? (digital / total) * 100 : 100;
  const enhanced = digPct >= 95;
  const limit = scheme === "44AD" ? (enhanced ? 30000000 : 20000000) : scheme === "44ADA" ? (enhanced ? 7500000 : 5000000) : 100000000;
  const auditNeeded = total > limit;
  const profit = scheme === "44AD" ? Math.round(digital * 0.06 + cash * 0.08) : scheme === "44ADA" ? Math.round(total * 0.5) : Math.max(0, total - expenses);

  return (
    <div className="space-y-6">
      <PageHeader title="Business & Professional Income" badge="44AD / 44ADA • Sec 58" subtitle="Presumptive taxation with 95% digital receipt threshold verification & tax audit applicability indicator" actions={<button onClick={() => updateDraft({ business_income: profit, has_business_income: profit > 0 })} className="tl-btn-primary">Sync to Calculator</button>} />
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-4">
        <StatCard label="Total Turnover / Receipts" value={formatINR(total)} />
        <StatCard label="Digital Receipts %" value={`${digPct.toFixed(1)}%`} tone={enhanced ? "emerald" : "amber"} sub={enhanced ? "Enhanced threshold unlocked" : "Standard threshold"} />
        <StatCard label="Deemed / Taxable Profit" value={formatINR(profit)} tone="emerald" />
        <StatCard label="Tax Audit Flag" value={auditNeeded ? "Required" : "Exempt"} tone={auditNeeded ? "rose" : "emerald"} sub={`Limit: ${formatINR(limit)}`} />
      </div>
      <div className="tl-card p-6 grid grid-cols-1 gap-4 md:grid-cols-2">
        <label className="block text-xs font-medium">Taxation Scheme<select className="tl-input mt-1" value={scheme} onChange={(e) => setScheme(e.target.value as any)}><option value="44ADA">44ADA / Sec 58 — Specified Profession (50%)</option><option value="44AD">44AD / Sec 58 — Small Business (6% / 8%)</option><option value="regular">Regular Books of Accounts</option></select></label>
        <NumberField label="Digital / Banking Receipts" value={digital} onChange={setDigital} />
        <NumberField label="Cash Receipts" value={cash} onChange={setCash} hint="Keep ≤ 5% for higher limit" />
        {scheme === "regular" && <NumberField label="Deductible Expenses + Depreciation" value={expenses} onChange={setExpenses} />}
      </div>
      <Notice>Under legacy Sec 44AD/44ADA (consolidated into Sec 58 under Income-tax Act, 2025), turnover limits extend to ₹3 Cr (business) and ₹75L (profession) when cash receipts do not exceed 5%.</Notice>
    </div>
  );
}