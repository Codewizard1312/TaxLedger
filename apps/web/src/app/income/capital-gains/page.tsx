"use client";

import React, { useState } from "react";
import { Plus, Trash2 } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { formatINR } from "@/lib/format";
import { Notice, PageHeader, StatCard } from "@/components/ui";
import { useTax } from "@/components/TaxContext";

interface Txn { asset_type: string; description: string; acquisition_date: string; disposal_date: string; acquisition_cost: number; sale_consideration: number; transfer_expenses: number; }

export default function CapitalGainsPage() {
  const { taxYearId, updateDraft } = useTax();
  const [txns, setTxns] = useState<Txn[]>([
    { asset_type: "listed_equity", description: "Infosys Shares (Demo)", acquisition_date: "2023-02-10", disposal_date: "2026-08-12", acquisition_cost: 220000, sale_consideration: 400000, transfer_expenses: 500 },
    { asset_type: "equity_mf", description: "Nifty 50 Index Fund", acquisition_date: "2026-01-15", disposal_date: "2026-07-01", acquisition_cost: 150000, sale_consideration: 205000, transfer_expenses: 0 },
    { asset_type: "real_estate", description: "Flat (Pre-23 Jul 2024)", acquisition_date: "2016-06-01", disposal_date: "2026-09-10", acquisition_cost: 3500000, sale_consideration: 6800000, transfer_expenses: 45000 },
    { asset_type: "vda", description: "Crypto Asset (Demo)", acquisition_date: "2025-05-01", disposal_date: "2026-07-20", acquisition_cost: 80000, sale_consideration: 120000, transfer_expenses: 0 },
  ]);
  const [res, setRes] = useState<any>(null);

  const compute = async () => {
    const r = await apiFetch("/api/tax/calculate", {
      method: "POST",
      body: JSON.stringify({ tax_year_id: taxYearId, regime: "new", capital_gains_txns: txns }),
    });
    setRes(r);
    updateDraft({
      stcg_111a: Number(r.capital_gains_stcg_111a),
      ltcg_112a: Number(r.capital_gains_ltcg_112a),
      ltcg_112: Number(r.capital_gains_ltcg_112),
      vda_income: Number(r.capital_gains_vda),
    });
  };

  return (
    <div className="space-y-6">
      <PageHeader title="Capital Gains Engine" badge="111A / 112A / 112 / VDA" subtitle="Date-dependent holding periods, CII grandfathering (pre-23 Jul 2024 real estate), loss set-off & VDA 30% tax" actions={<><button onClick={() => setTxns([...txns, { asset_type: "listed_equity", description: "New Trade", acquisition_date: "2024-01-01", disposal_date: "2026-09-01", acquisition_cost: 100000, sale_consideration: 135000, transfer_expenses: 0 }])} className="tl-btn-secondary"><Plus className="h-4 w-4" /> Add Trade</button><button onClick={compute} className="tl-btn-primary">Compute Capital Gains</button></>} />
      {res && (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-4">
          <StatCard label="STCG 111A / 196 (20%)" value={formatINR(res.capital_gains_stcg_111a)} />
          <StatCard label="LTCG 112A / 198 (12.5%)" value={formatINR(res.capital_gains_ltcg_112a)} sub="₹1.25L annual exemption" />
          <StatCard label="LTCG 112 / 197 (Property)" value={formatINR(res.capital_gains_ltcg_112)} />
          <StatCard label="Total Special-Rate Tax" value={formatINR(res.special_rate_tax)} tone="emerald" sub="Excluded from 87A/156 rebate" />
        </div>
      )}
      {res?.warnings?.map((w: string, i: number) => <Notice key={i} kind="warn">{w}</Notice>)}
      <div className="tl-card overflow-x-auto">
        <table className="w-full text-xs">
          <thead><tr className="border-b border-[var(--border)] bg-[var(--surface-muted)] text-left text-slate-500"><th className="p-3">Asset Type</th><th className="p-3">Description</th><th className="p-3">Acquired</th><th className="p-3">Sold</th><th className="p-3">Cost (₹)</th><th className="p-3">Sale (₹)</th><th className="p-3"></th></tr></thead>
          <tbody className="divide-y divide-[var(--border)]">
            {txns.map((t, i) => (
              <tr key={i}>
                <td className="p-2"><select className="tl-input py-1 text-xs" value={t.asset_type} onChange={(e) => setTxns(txns.map((x, idx) => idx === i ? { ...x, asset_type: e.target.value } : x))}><option value="listed_equity">Listed Equity</option><option value="equity_mf">Equity MF</option><option value="debt_mf">Debt MF</option><option value="real_estate">Real Estate</option><option value="unlisted_share">Unlisted Share</option><option value="gold">Gold</option><option value="bonds">Bonds</option><option value="vda">VDA / Crypto</option></select></td>
                <td className="p-2"><input className="tl-input py-1 text-xs" value={t.description} onChange={(e) => setTxns(txns.map((x, idx) => idx === i ? { ...x, description: e.target.value } : x))} /></td>
                <td className="p-2"><input type="date" className="tl-input py-1 text-xs" value={t.acquisition_date} onChange={(e) => setTxns(txns.map((x, idx) => idx === i ? { ...x, acquisition_date: e.target.value } : x))} /></td>
                <td className="p-2"><input type="date" className="tl-input py-1 text-xs" value={t.disposal_date} onChange={(e) => setTxns(txns.map((x, idx) => idx === i ? { ...x, disposal_date: e.target.value } : x))} /></td>
                <td className="p-2"><input type="number" className="tl-input py-1 text-xs tabular-nums" value={t.acquisition_cost} onChange={(e) => setTxns(txns.map((x, idx) => idx === i ? { ...x, acquisition_cost: Number(e.target.value) } : x))} /></td>
                <td className="p-2"><input type="number" className="tl-input py-1 text-xs tabular-nums" value={t.sale_consideration} onChange={(e) => setTxns(txns.map((x, idx) => idx === i ? { ...x, sale_consideration: Number(e.target.value) } : x))} /></td>
                <td className="p-2"><button onClick={() => setTxns(txns.filter((_, idx) => idx !== i))} className="text-rose-500 p-1"><Trash2 className="h-4 w-4" /></button></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}