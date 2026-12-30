"use client";

import React, { useState } from "react";
import { Download, FileSpreadsheet, FileText } from "lucide-react";
import { API_BASE, downloadBlob } from "@/lib/api";
import { Notice, PageHeader } from "@/components/ui";
import { useTax } from "@/components/TaxContext";

const DATASETS = [
  ["taxpayers", "1,000 Taxpayer Profiles (CSV)"],
  ["ca_firms", "100 Fictional CA Firms (CSV)"],
  ["salary_records", "5,000 Salary Records (CSV)"],
  ["capital_gains_txns", "10,000 Capital Gains Trades (CSV)"],
  ["bank_interest_records", "5,000 Bank Interest Records (CSV)"],
  ["tds_tcs_records", "10,000 TDS & TCS Records (CSV)"],
  ["deduction_records", "2,000 Deduction Records (CSV)"],
  ["itr_records", "1,000 ITR Prep Records (CSV)"],
  ["compliance_tasks", "500 Compliance Tasks (CSV)"],
];

export default function ReportsPage() {
  const { toApiPayload, taxYearId } = useTax();
  const [msg, setMsg] = useState("");

  const exportJson = () => {
    const blob = new Blob([JSON.stringify({ watermark: "DEMO - INTERNAL WORKSHEET - NOT FOR OFFICIAL FILING", tax_year_id: taxYearId, payload: toApiPayload() }, null, 2)], { type: "application/json" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `taxledger-${taxYearId}-worksheet.json`;
    a.click();
  };

  return (
    <div className="space-y-6">
      <PageHeader title="Financial Reports & Exports" badge="DEMO Watermarked" subtitle="Download TaxLedger PDF computation reports, Excel workbooks, internal JSON worksheets & reproducible synthetic CSV datasets" />
      {msg && <Notice kind="info">{msg}</Notice>}
      <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
        <button onClick={() => downloadBlob("/api/reports/computation-pdf", toApiPayload({ tax_year_id: taxYearId }), `taxledger-${taxYearId}-computation.pdf`).catch((e) => setMsg(e.message))} className="tl-card p-6 text-left transition hover:border-emerald-500">
          <FileText className="h-7 w-7 text-emerald-600 mb-3" />
          <div className="font-bold">Tax Computation PDF</div>
          <div className="text-xs text-slate-500 mt-1">Watermarked ReportLab summary with calculation trace & official source URL.</div>
        </button>
        <button onClick={() => downloadBlob("/api/reports/computation-xlsx", toApiPayload({ tax_year_id: taxYearId }), `taxledger-${taxYearId}-worksheet.xlsx`).catch((e) => setMsg(e.message))} className="tl-card p-6 text-left transition hover:border-emerald-500">
          <FileSpreadsheet className="h-7 w-7 text-emerald-600 mb-3" />
          <div className="font-bold">Multi-Sheet Excel Workbook</div>
          <div className="text-xs text-slate-500 mt-1">Side-by-side regime comparison & full calculation trace (.xlsx).</div>
        </button>
        <button onClick={exportJson} className="tl-card p-6 text-left transition hover:border-emerald-500">
          <Download className="h-7 w-7 text-emerald-600 mb-3" />
          <div className="font-bold">Internal JSON Worksheet</div>
          <div className="text-xs text-slate-500 mt-1">Labelled internal preparation draft (NOT government-filing JSON).</div>
        </button>
      </div>

      <div className="tl-card p-5">
        <h2 className="text-sm font-bold mb-3">Synthetic Portfolio Dataset Downloads (Seed 20261230)</h2>
        <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-2 lg:grid-cols-3">
          {DATASETS.map(([key, label]) => (
            <a key={key} href={`${API_BASE}/api/reports/dataset-csv/${key}`} className="flex items-center justify-between rounded-lg border border-[var(--border)] px-3.5 py-2.5 text-xs font-medium hover:border-emerald-500 hover:text-emerald-600">
              <span>{label}</span>
              <Download className="h-3.5 w-3.5 shrink-0" />
            </a>
          ))}
        </div>
      </div>
    </div>
  );
}