"use client";

import React, { useState } from "react";
import { CheckCircle2 } from "lucide-react";
import { Notice, PageHeader } from "@/components/ui";
import { useTax } from "@/components/TaxContext";

export default function TaxpayerProfilePage() {
  const { draft, updateDraft, taxYearId } = useTax();
  const [name, setName] = useState("Aarav Verma (Demo)");
  const [pan, setPan] = useState("DMABP1001A");
  const [employer, setEmployer] = useState("Apex InfoSystems Pvt Ltd");
  const [city, setCity] = useState("Bengaluru");
  const [saved, setSaved] = useState(false);

  const maskPan = (p: string) => (p.length === 10 ? `${p.slice(0, 2)}***${p.slice(5, 7)}**${p[9]}` : "****");

  return (
    <div className="space-y-6">
      <PageHeader title="Taxpayer Profile" badge={taxYearId} subtitle="Minimal necessary taxpayer data • Sensitive identifiers masked in UI • No Aadhaar or bank numbers collected in public demo" />
      <Notice kind="warn">Public portfolio demo mode: use clearly fictional identifiers only. Do not enter real PAN, Aadhaar, or full bank account numbers.</Notice>
      <div className="tl-card p-6 grid grid-cols-1 gap-4 md:grid-cols-2">
        <label className="block text-xs font-medium">Taxpayer Name<input className="tl-input mt-1" value={name} onChange={(e) => setName(e.target.value)} /></label>
        <label className="block text-xs font-medium">Demo PAN (Masked: <span className="font-mono">{maskPan(pan)}</span>)<input className="tl-input mt-1 font-mono" maxLength={10} value={pan} onChange={(e) => setPan(e.target.value.toUpperCase())} /></label>
        <label className="block text-xs font-medium">Age<input type="number" className="tl-input mt-1" value={draft.age} onChange={(e) => updateDraft({ age: Number(e.target.value) })} /></label>
        <label className="block text-xs font-medium">Residential Status<select className="tl-input mt-1" value={draft.residential_status} onChange={(e) => updateDraft({ residential_status: e.target.value as any })}><option value="resident">Resident</option><option value="rnor">RNOR</option><option value="nri">Non-Resident (NRI)</option></select></label>
        <label className="block text-xs font-medium">Taxpayer Category<select className="tl-input mt-1" value={draft.category} onChange={(e) => updateDraft({ category: e.target.value as any })}><option value="individual">Individual</option><option value="senior">Senior Citizen (60–79)</option><option value="super_senior">Super Senior Citizen (80+)</option><option value="huf">HUF</option></select></label>
        <label className="block text-xs font-medium">Selected Tax Regime<select className="tl-input mt-1" value={draft.regime} onChange={(e) => updateDraft({ regime: e.target.value as any })}><option value="new">New Regime (Default)</option><option value="old">Old Regime</option></select></label>
        <label className="block text-xs font-medium">Employer Name<input className="tl-input mt-1" value={employer} onChange={(e) => setEmployer(e.target.value)} /></label>
        <label className="block text-xs font-medium">City / Jurisdiction<input className="tl-input mt-1" value={city} onChange={(e) => setCity(e.target.value)} /></label>
        <div className="md:col-span-2 flex items-center gap-3 pt-2">
          <button onClick={() => { setSaved(true); setTimeout(() => setSaved(false), 2500); }} className="tl-btn-primary">Save Local Demo Profile</button>
          {saved && <span className="inline-flex items-center gap-1 text-xs font-semibold text-emerald-600"><CheckCircle2 className="h-4 w-4" /> Synced to calculator draft</span>}
        </div>
      </div>
    </div>
  );
}