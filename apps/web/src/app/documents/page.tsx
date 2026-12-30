"use client";

import React, { useEffect, useState } from "react";
import { CheckCircle2, FileScan, UploadCloud } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { Notice, PageHeader } from "@/components/ui";

export default function DocumentsPage() {
  const [parsed, setParsed] = useState<any>(null);
  const [history, setHistory] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [msg, setMsg] = useState("");

  const loadHistory = () => apiFetch("/api/documents").then((d) => setHistory(d.documents || [])).catch(() => {});
  useEffect(() => { loadHistory(); }, []);

  const onFile = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setLoading(true);
    setMsg("");
    try {
      const fd = new FormData();
      fd.append("file", file);
      const res = await apiFetch("/api/documents/parse", { method: "POST", body: fd });
      setParsed(res);
      loadHistory();
    } catch (err: any) {
      setMsg(err.message);
    } finally {
      setLoading(false);
    }
  };

  const confirm = async (id: number) => {
    await apiFetch(`/api/documents/${id}/confirm`, { method: "PATCH", body: JSON.stringify({ review_status: "Confirmed by User" }) });
    setMsg("Document fields marked as human-reviewed.");
    loadHistory();
  };

  return (
    <div className="space-y-6">
      <PageHeader title="Document Upload & Intelligent Extraction" badge="PyMuPDF • Human Review" subtitle="Upload Form 16, Form 26AS, AIS, salary slips, broker CSV/Excel statements for classification & structured extraction" />
      <Notice kind="warn">All extracted fields strictly require human review before incorporation into final tax calculations. Do not upload real sensitive documents to the public demo.</Notice>
      {msg && <Notice kind="success">{msg}</Notice>}

      <label className="tl-card flex flex-col items-center justify-center gap-2 border-2 border-dashed border-emerald-500/40 p-10 text-center cursor-pointer hover:bg-emerald-50/30 dark:hover:bg-emerald-950/20">
        <UploadCloud className="h-9 w-9 text-emerald-600" />
        <div className="text-sm font-bold">{loading ? "Parsing document with PyMuPDF / Pandas…" : "Click to upload PDF, CSV, Excel (.xlsx), or TXT"}</div>
        <div className="text-xs text-slate-500">Max 10 MB • Synthetic Form 16 & Broker CSV samples available in /reports</div>
        <input type="file" className="hidden" accept=".pdf,.csv,.xlsx,.xls,.txt,.json" onChange={onFile} />
      </label>

      {parsed && (
        <div className="tl-card p-5 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2"><FileScan className="h-5 w-5 text-emerald-600" /><h2 className="text-sm font-bold">{parsed.filename}</h2></div>
            <span className="rounded-full bg-emerald-50 px-3 py-1 text-xs font-semibold text-emerald-700 dark:bg-emerald-950/60 dark:text-emerald-300">{parsed.document_type} ({Math.round(parsed.classification_confidence * 100)}% conf.)</span>
          </div>
          {parsed.extracted_fields?.length > 0 && (
            <table className="w-full text-xs sm:text-sm">
              <thead><tr className="border-b border-[var(--border)] text-left text-xs text-slate-500"><th className="py-2">Field</th><th className="py-2">Extracted Value</th><th className="py-2">Page Ref</th><th className="py-2">Confidence</th><th className="py-2">Status</th></tr></thead>
              <tbody className="divide-y divide-[var(--border)]">
                {parsed.extracted_fields.map((f: any) => (
                  <tr key={f.field_key}><td className="py-2 font-medium">{f.label}</td><td className="py-2 font-mono font-semibold">{f.value}</td><td className="py-2 text-xs text-slate-500">{f.page_reference}</td><td className="py-2">{Math.round(f.confidence * 100)}%</td><td className="py-2"><span className="rounded bg-amber-50 px-2 py-0.5 text-[11px] font-semibold text-amber-700 dark:bg-amber-950/60 dark:text-amber-300">{f.validation_status}</span></td></tr>
                ))}
              </tbody>
            </table>
          )}
          {parsed.warnings?.map((w: string, i: number) => <Notice key={i} kind="warn">{w}</Notice>)}
          {parsed.record_id && (
            <button onClick={() => confirm(parsed.record_id)} className="tl-btn-primary"><CheckCircle2 className="h-4 w-4" /> Confirm Reviewed Extraction</button>
          )}
        </div>
      )}

      {history.length > 0 && (
        <div className="tl-card p-5 overflow-x-auto">
          <h2 className="text-sm font-bold mb-3">Recent Firm Document Extractions</h2>
          <table className="w-full text-xs">
            <thead><tr className="border-b border-[var(--border)] text-left text-slate-500"><th className="py-2">File</th><th className="py-2">Classified Type</th><th className="py-2">Confidence</th><th className="py-2">Review Status</th><th className="py-2">Action</th></tr></thead>
            <tbody className="divide-y divide-[var(--border)]">
              {history.map((h) => (
                <tr key={h.id}><td className="py-2 font-medium">{h.filename}</td><td className="py-2">{h.document_type}</td><td className="py-2">{Math.round(Number(h.confidence) * 100)}%</td><td className="py-2">{h.review_status}</td><td className="py-2">{h.review_status !== "Confirmed by User" && <button onClick={() => confirm(h.id)} className="text-emerald-600 font-semibold hover:underline">Confirm</button>}</td></tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}