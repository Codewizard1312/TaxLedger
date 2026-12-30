"use client";

import React, { useEffect, useState } from "react";
import { Download } from "lucide-react";
import { API_BASE, apiFetch } from "@/lib/api";
import { Notice, PageHeader } from "@/components/ui";
import { useTax } from "@/components/TaxContext";

export default function CompliancePage() {
  const { taxYearId } = useTax();
  const [deadlines, setDeadlines] = useState<any[]>([]);
  const [tasks, setTasks] = useState<any[]>([]);
  const [cat, setCat] = useState("All");

  useEffect(() => {
    apiFetch(`/api/compliance/deadlines?tax_year_id=${taxYearId}`).then((d) => setDeadlines(d.deadlines || [])).catch(() => {});
    apiFetch("/api/compliance/tasks").then((d) => setTasks(d.tasks || [])).catch(() => {});
  }, [taxYearId]);

  const filtered = cat === "All" ? deadlines : deadlines.filter((d) => d.category === cat);

  return (
    <div className="space-y-6">
      <PageHeader
        title="Compliance Calendar"
        badge={taxYearId}
        subtitle="Year-specific statutory deadlines for advance tax, ITR filing, tax audit & revised returns"
        actions={<a href={`${API_BASE}/api/compliance/calendar.ics?tax_year_id=${taxYearId}`} className="tl-btn-primary"><Download className="h-4 w-4" /> Download .ics Calendar</a>}
      />
      <div className="flex flex-wrap gap-2">
        {["All", "Advance Tax", "ITR Filing", "Tax Audit", "Revised / Belated"].map((c) => (
          <button key={c} onClick={() => setCat(c)} className={`rounded-full px-3 py-1 text-xs font-semibold transition ${cat === c ? "bg-emerald-600 text-white" : "bg-[var(--surface)] border border-[var(--border)]"}`}>{c}</button>
        ))}
      </div>
      <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
        {filtered.map((d) => (
          <div key={d.id} className="tl-card p-4 flex items-start justify-between gap-3">
            <div>
              <span className="text-[10px] font-bold uppercase tracking-wider text-emerald-600">{d.category}</span>
              <div className="font-bold text-sm mt-0.5">{d.title}</div>
              <div className="text-xs text-slate-500 mt-1">{d.applies_to}</div>
            </div>
            <span className="shrink-0 rounded-lg bg-slate-100 dark:bg-slate-800 px-3 py-1.5 text-xs font-bold tabular-nums">{d.date}</span>
          </div>
        ))}
      </div>
      <div className="tl-card p-5 overflow-x-auto">
        <h2 className="text-sm font-bold mb-3">Firm Compliance Tasks ({tasks.length})</h2>
        <table className="w-full text-xs">
          <thead><tr className="border-b border-[var(--border)] text-left text-slate-500"><th className="py-2">Task</th><th className="py-2">Due Date</th><th className="py-2">Priority</th><th className="py-2">Status</th></tr></thead>
          <tbody className="divide-y divide-[var(--border)]">
            {tasks.slice(0, 12).map((t) => (
              <tr key={t.id}><td className="py-2 font-medium">{t.title}</td><td className="py-2 tabular-nums">{t.due_date}</td><td className="py-2">{t.priority}</td><td className="py-2">{t.status}</td></tr>
            ))}
          </tbody>
        </table>
      </div>
      <Notice>Verify official CBDT notifications for any deadline extensions before final client communication.</Notice>
    </div>
  );
}