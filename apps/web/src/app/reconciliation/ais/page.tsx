"use client";

import React, { useEffect, useState } from "react";
import { apiFetch } from "@/lib/api";
import { formatINR } from "@/lib/format";
import { Notice, PageHeader } from "@/components/ui";

export default function AISPage() {
  const [items, setItems] = useState<any[]>([]);
  const [resolved, setResolved] = useState<Record<string, boolean>>({});

  useEffect(() => {
    apiFetch("/api/reconciliation/ais").then((d) => setItems(d.items || [])).catch(() => {});
  }, []);

  return (
    <div className="space-y-6">
      <PageHeader title="AIS & Form 26AS Reconciliation" badge="Discrepancy Workspace" subtitle="Compare declared income vs employer/SFT-reported figures and flag missing income or credit mismatches" />
      <Notice kind="warn">Do not automatically treat every AIS line as taxable income (e.g. gross SFT equity sales require cost of acquisition verification).</Notice>
      <div className="tl-card overflow-x-auto">
        <table className="w-full text-sm">
          <thead><tr className="border-b border-[var(--border)] bg-[var(--surface-muted)] text-left text-xs text-slate-500"><th className="px-4 py-3">Category</th><th className="px-4 py-3">Reporting Entity</th><th className="px-4 py-3 text-right">Declared</th><th className="px-4 py-3 text-right">AIS Reported</th><th className="px-4 py-3 text-right">TDS 26AS</th><th className="px-4 py-3">Status</th><th className="px-4 py-3">Action</th></tr></thead>
          <tbody className="divide-y divide-[var(--border)] tabular-nums">
            {items.map((r) => {
              const isDone = r.status === "Matched" || resolved[r.id];
              return (
                <tr key={r.id}>
                  <td className="px-4 py-3"><div className="font-semibold">{r.category}</div><div className="text-[11px] text-slate-500">{r.note}</div></td>
                  <td className="px-4 py-3 text-xs">{r.source}</td>
                  <td className="px-4 py-3 text-right">{formatINR(r.declared)}</td>
                  <td className="px-4 py-3 text-right font-semibold">{formatINR(r.ais_reported)}</td>
                  <td className="px-4 py-3 text-right">{formatINR(r.tds_26as)}</td>
                  <td className="px-4 py-3"><span className={`rounded-full px-2.5 py-0.5 text-[11px] font-semibold ${isDone ? "bg-emerald-50 text-emerald-700 dark:bg-emerald-950/60 dark:text-emerald-300" : "bg-amber-50 text-amber-700 dark:bg-amber-950/60 dark:text-amber-300"}`}>{resolved[r.id] ? "Reviewed" : r.status}</span></td>
                  <td className="px-4 py-3">{!isDone && <button onClick={() => setResolved({ ...resolved, [r.id]: true })} className="text-xs font-semibold text-emerald-600 hover:underline">Mark Reviewed</button>}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}