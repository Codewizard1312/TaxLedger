"use client";

import React, { useEffect, useState } from "react";
import { ExternalLink } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { Notice, PageHeader } from "@/components/ui";

export default function AdminRulesPage() {
  const [rules, setRules] = useState<any[]>([]);
  const [crosswalk, setCrosswalk] = useState<any[]>([]);
  const [cii, setCii] = useState<Record<string, number>>({});
  const [logs, setLogs] = useState<any[]>([]);

  useEffect(() => {
    apiFetch("/api/admin/rules").then((d) => { setRules(d.rules || []); setLogs(d.audit_logs || []); }).catch(() => {});
    apiFetch("/api/tax/rules/crosswalk").then((d) => setCrosswalk(d.crosswalk || [])).catch(() => {});
    apiFetch("/api/tax/rules/cii").then((d) => setCii(d.cii || {})).catch(() => {});
  }, []);

  return (
    <div className="space-y-6">
      <PageHeader title="Administration & Tax-Rule Management" badge="Versioned Lifecycle" subtitle="Draft → Verified → Tested → Approved → Published → Archived • Official source registry, CII & 1961↔2025 section crosswalk" />
      <Notice>Lifecycle mutations require <strong>firm_admin</strong> role via JWT. Historical computations always preserve their original rule version.</Notice>

      <div className="tl-card p-5 overflow-x-auto">
        <h2 className="text-sm font-bold mb-3">Tax Year Legislation Versions</h2>
        <table className="w-full text-xs sm:text-sm">
          <thead><tr className="border-b border-[var(--border)] text-left text-xs text-slate-500"><th className="py-2">Rule ID</th><th className="py-2">Tax Year</th><th className="py-2">Legislation</th><th className="py-2">Status</th><th className="py-2">Verified</th><th className="py-2">Source</th></tr></thead>
          <tbody className="divide-y divide-[var(--border)]">
            {rules.map((r) => (
              <tr key={r.id}>
                <td className="py-2 font-mono text-xs">{r.id}</td>
                <td className="py-2 font-semibold">{r.tax_year_id}</td>
                <td className="py-2">{r.legislation}</td>
                <td className="py-2"><span className="rounded-full bg-emerald-50 px-2.5 py-0.5 text-[11px] font-semibold text-emerald-700 dark:bg-emerald-950/60 dark:text-emerald-300">{r.lifecycle_status}</span></td>
                <td className="py-2 tabular-nums text-xs">{r.verified_date}</td>
                <td className="py-2"><a href={r.source_url} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 text-emerald-600 hover:underline text-xs">Official <ExternalLink className="h-3 w-3" /></a></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="tl-card p-5 overflow-x-auto">
        <h2 className="text-sm font-bold mb-3">Section Crosswalk: Income Tax Act, 1961 ↔ Income-tax Act, 2025</h2>
        <table className="w-full text-xs">
          <thead><tr className="border-b border-[var(--border)] text-left text-slate-500"><th className="py-2">Provision</th><th className="py-2">1961 Act</th><th className="py-2">2025 Act (eff. 1 Apr 2026)</th><th className="py-2">Status</th></tr></thead>
          <tbody className="divide-y divide-[var(--border)]">
            {crosswalk.map((row) => (
              <tr key={row.key}><td className="py-2 font-medium">{row.title}</td><td className="py-2 font-mono">{row.act_1961}</td><td className="py-2 font-mono font-bold text-emerald-600">{row.act_2025}</td><td className="py-2 uppercase text-[10px] font-bold text-slate-500">{row.status}</td></tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
        <div className="tl-card p-5">
          <h2 className="text-sm font-bold mb-3">Cost Inflation Index (CII 2001–02 to 2026–27)</h2>
          <div className="grid grid-cols-3 sm:grid-cols-4 gap-2 text-xs tabular-nums">
            {Object.entries(cii).map(([yr, val]) => (
              <div key={yr} className="rounded-lg border border-[var(--border)] p-2 flex justify-between"><span className="text-slate-500">{yr}</span><strong>{val}</strong></div>
            ))}
          </div>
        </div>
        <div className="tl-card p-5">
          <h2 className="text-sm font-bold mb-3">Recent Security & Rule Audit Trail</h2>
          <div className="space-y-2 text-xs">
            {logs.map((l) => (
              <div key={l.id} className="flex justify-between gap-2 border-b border-[var(--border)] pb-1.5">
                <div><strong>{l.action}</strong> <span className="text-slate-400">({l.actor})</span></div>
                <span className="text-slate-500 font-mono">{l.firm_id}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}