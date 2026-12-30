"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { Plus, Search, X } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { formatINR, RETURN_STAGE_COLORS } from "@/lib/format";
import { Notice, PageHeader } from "@/components/ui";
import { useTax } from "@/components/TaxContext";

export default function ClientsPage() {
  const { user } = useTax();
  const [clients, setClients] = useState<any[]>([]);
  const [firmId, setFirmId] = useState("FIRM-001");
  const [search, setSearch] = useState("");
  const [regimeFilter, setRegimeFilter] = useState("");
  const [showNew, setShowNew] = useState(false);
  const [msg, setMsg] = useState("");
  const [form, setForm] = useState({ full_name: "", pan: "DMZZP9012K", city: "Mumbai", gross_income_est: 1650000, preferred_regime: "new", fee_inr: 6500 });

  const load = () => {
    const q = new URLSearchParams();
    if (search) q.set("search", search);
    if (regimeFilter) q.set("regime", regimeFilter);
    apiFetch(`/api/clients?${q.toString()}`).then((d) => { setClients(d.clients || []); setFirmId(d.firm_id); }).catch((e) => setMsg(e.message));
  };

  useEffect(() => { load(); /* eslint-disable-next-line react-hooks/exhaustive-deps */ }, [search, regimeFilter, user]);

  const onboard = async () => {
    setMsg("");
    try {
      await apiFetch("/api/clients", { method: "POST", body: JSON.stringify(form) });
      setShowNew(false);
      setMsg("Client onboarded in isolated firm workspace.");
      load();
    } catch (e: any) {
      setMsg(e.message + " (Sign in first via /login to create records)");
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Client Management"
        badge={`${firmId} • ${clients.length} Clients`}
        subtitle="Tenant-isolated CA client directory with masked PANs, regime elections, associate assignment & fee status"
        actions={<button onClick={() => setShowNew(true)} className="tl-btn-primary"><Plus className="h-4 w-4" /> Onboard Client</button>}
      />

      {msg && <Notice kind="info">{msg}</Notice>}

      <div className="tl-card p-4 flex flex-col sm:flex-row gap-3">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-slate-400" />
          <input className="tl-input pl-9" placeholder="Search client name, ID, or city…" value={search} onChange={(e) => setSearch(e.target.value)} />
        </div>
        <select className="tl-input sm:w-44" value={regimeFilter} onChange={(e) => setRegimeFilter(e.target.value)}>
          <option value="">All Regimes</option>
          <option value="new">New Regime</option>
          <option value="old">Old Regime</option>
        </select>
        <Link href="/login" className="tl-btn-secondary justify-center">Switch Firm</Link>
      </div>

      <div className="tl-card overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-[var(--border)] bg-[var(--surface-muted)] text-left text-xs text-slate-500">
              <th className="px-4 py-3">Client</th>
              <th className="px-4 py-3">Masked PAN</th>
              <th className="px-4 py-3">City</th>
              <th className="px-4 py-3">Tax Year</th>
              <th className="px-4 py-3">Regime</th>
              <th className="px-4 py-3">Associate</th>
              <th className="px-4 py-3 text-right">Fee</th>
              <th className="px-4 py-3">Return Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-[var(--border)]">
            {clients.map((c) => (
              <tr key={c.id} className="hover:bg-slate-50/70 dark:hover:bg-slate-800/30">
                <td className="px-4 py-3"><div className="font-semibold">{c.full_name}</div><div className="text-[11px] text-slate-400">{c.id}</div></td>
                <td className="px-4 py-3 font-mono text-xs">{c.pan_masked}</td>
                <td className="px-4 py-3 text-xs">{c.city}</td>
                <td className="px-4 py-3 text-xs font-medium">{c.tax_year_id}</td>
                <td className="px-4 py-3"><span className="rounded bg-slate-100 dark:bg-slate-800 px-2 py-0.5 text-[11px] font-semibold uppercase">{c.preferred_regime}</span></td>
                <td className="px-4 py-3 text-xs">{c.assigned_associate}</td>
                <td className="px-4 py-3 text-right tabular-nums text-xs font-semibold">{formatINR(c.fee_inr)}</td>
                <td className="px-4 py-3"><span className={`rounded-full px-2.5 py-0.5 text-[11px] font-semibold ${RETURN_STAGE_COLORS[c.return_status] || ""}`}>{c.return_status}</span></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {showNew && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/60 p-4">
          <div className="tl-card w-full max-w-md p-6 space-y-3">
            <div className="flex items-center justify-between"><h2 className="text-base font-bold">Onboard New Demo Client</h2><button onClick={() => setShowNew(false)}><X className="h-4 w-4" /></button></div>
            <label className="block text-xs font-medium">Full Name<input className="tl-input mt-1" value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} /></label>
            <label className="block text-xs font-medium">Demo PAN (AAAAA9999A)<input className="tl-input mt-1" value={form.pan} onChange={(e) => setForm({ ...form, pan: e.target.value.toUpperCase() })} /></label>
            <div className="grid grid-cols-2 gap-3">
              <label className="block text-xs font-medium">City<input className="tl-input mt-1" value={form.city} onChange={(e) => setForm({ ...form, city: e.target.value })} /></label>
              <label className="block text-xs font-medium">Fee (INR)<input type="number" className="tl-input mt-1" value={form.fee_inr} onChange={(e) => setForm({ ...form, fee_inr: Number(e.target.value) })} /></label>
            </div>
            <button onClick={onboard} className="tl-btn-primary w-full justify-center">Create Client Record</button>
          </div>
        </div>
      )}
    </div>
  );
}