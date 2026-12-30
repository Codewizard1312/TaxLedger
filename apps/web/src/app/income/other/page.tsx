"use client";

import React, { useState } from "react";
import { formatINR } from "@/lib/format";
import { Notice, NumberField, PageHeader, StatCard } from "@/components/ui";
import { useTax } from "@/components/TaxContext";

export default function OtherSourcesPage() {
  const { updateDraft } = useTax();
  const [savings, setSavings] = useState(14500);
  const [fd, setFd] = useState(32000);
  const [dividends, setDividends] = useState(18000);
  const [fp, setFp] = useState(0);
  const [gifts, setGifts] = useState(0);
  const [lottery, setLottery] = useState(0);
  const [foreign, setForeign] = useState(0);

  const fpTaxable = Math.max(0, fp - Math.min(fp / 3, 25000));
  const normal = savings + fd + dividends + fpTaxable + gifts + foreign;

  return (
    <div className="space-y-6">
      <PageHeader title="Other Sources of Income" badge="Slab vs Special Rate" subtitle="Savings/FD interest, dividends, family pension, gifts, lottery (30%) & foreign income flags" actions={<button onClick={() => updateDraft({ other_income: normal })} className="tl-btn-primary">Sync Normal Income</button>} />
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <StatCard label="Normal Slab-Rate Total" value={formatINR(normal)} />
        <StatCard label="Lottery / Winnings (30%)" value={formatINR(lottery)} tone="amber" />
        <StatCard label="Foreign Income Flag" value={foreign > 0 ? "CA Review" : "None"} tone={foreign > 0 ? "rose" : "emerald"} />
      </div>
      <div className="tl-card p-6 grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
        <NumberField label="Savings Bank Interest" value={savings} onChange={setSavings} />
        <NumberField label="Fixed Deposit Interest" value={fd} onChange={setFd} />
        <NumberField label="Dividends" value={dividends} onChange={setDividends} />
        <NumberField label="Family Pension" value={fp} onChange={setFp} hint="1/3 or ₹25k ded (New)" />
        <NumberField label="Taxable Gifts" value={gifts} onChange={setGifts} />
        <NumberField label="Lottery / Game Winnings" value={lottery} onChange={setLottery} hint="Flat 30%" />
        <NumberField label="Foreign Income" value={foreign} onChange={setForeign} hint="DTAA / Sch FA review" />
      </div>
      {foreign > 0 && <Notice kind="warn">Foreign income detected: DTAA relief and Schedule FA disclosures require qualified Chartered Accountant review.</Notice>}
    </div>
  );
}