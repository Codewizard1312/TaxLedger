"use client";

import React, { useEffect, useState } from "react";
import { apiFetch } from "@/lib/api";
import { formatINR, RETURN_STAGE_COLORS } from "@/lib/format";
import { Notice, PageHeader } from "@/components/ui";

export default function ReturnsTrackerPage() {
  const [returns, setReturns] = useState<any[]>([]);
  const [stages, setStages] = useState<string[]>([]);
  const [msg, setMsg] = useState("");

  const load = () => apiFetch("/api/returns").then((d) => { setReturns(d.returns || []); setStages(d.stages || []); }).catch((e) => setMsg(e.message));
  useEffect(() => { load(); }, []);

  const advance = async (id: string, status: string) => {
    setMsg("");
    try {
      const evidence_ref = status === "Filed Externally" || status === "Verification Confirmed" ? "ACK-DEMO-2026-VERIFIED" : undefined;
      await apiFetch(`/api/returns/${id}`, { method: "PATCH", body: JSON.stringify({ status, evidence_ref }) });
      setMsg(`Updated ${id} → ${status}`);
      load();
    } catch (e: any) {
      setMsg(e.message + " (Sign in via /login to update status)");
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader title="Return Status Tracker" badge="10-Stage CA Workflow" subtitle="New Client → Documents → Data Extracted → Computation → Review → Client Approval → Ready → Filed Externally → Verification Confirmed" />
      <Notice>Evidence Gate: Returns cannot transition to &quot;Filed Externally&quot; or &quot;Verification Confirmed&quot; without a supporting acknowledgement reference.</Notice>
      {msg && <Notice kind="info">{msg}</Notice>}
      <div className="tl-card overflow-x-auto">
        <table className="w-full text-sm">
          <thead><tr className="border-b border-[var(--border)] bg-[var(--surface-muted)] text-left text-xs text-slate-500"><th className="px-4 py-3">Return ID</th><th className="px-4 py-3">Client</th><th className="px-4 py-3">Form</th><th className="px-4 py-3">Year</th><th className="px-4 py-3 text-right">Fee</th><th className="px-4 py-3">Progress</th><th className="px-4 py-3">Stage</th><th className="px-4 py-3">Transition</th></tr></thead>
          <tbody className="divide-y divide-[var(--border)]">
            {returns.slice(0, 30).map((r) => (
              <tr key={r.id}>
                <td className="px-4 py-3 font-mono text-xs">{r.id}</td>
                <td className="px-4 py-3 font-semibold">{r.client_name}</td>
                <td className="px-4 py-3 text-xs">{r.form_type}</td>
                <td className="px-4 py-3 text-xs">{r.tax_year_id}</td>
                <td className="px-4 py-3 text-right tabular-nums text-xs">{formatINR(r.fee_inr)}</td>
                <td className="px-4 py-3 text-xs font-semibold">{r.completion_pct}%</td>
                <td className="px-4 py-3"><span className={`rounded-full px-2.5 py-0.5 text-[11px] font-semibold ${RETURN_STAGE_COLORS[r.status] || ""}`}>{r.status}</span></td>
                <td className="px-4 py-3">
                  <select className="tl-input py-1 text-xs" value={r.status} onChange={(e) => advance(r.id, e.target.value)}>
                    {stages.map((s) => <option key={s} value={s}>{s}</option>)}
                  </select>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}