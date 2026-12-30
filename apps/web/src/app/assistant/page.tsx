"use client";

import React, { useState } from "react";
import { BookOpenCheck, ExternalLink, Send } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { Notice, PageHeader } from "@/components/ui";
import { useTax } from "@/components/TaxContext";

export default function AssistantPage() {
  const { taxYearId } = useTax();
  const [query, setQuery] = useState("What are the TY 2026-27 new regime slabs and rebate threshold?");
  const [ans, setAns] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const ask = async (q?: string) => {
    setLoading(true);
    try {
      const res = await apiFetch("/api/assistant/query", {
        method: "POST",
        body: JSON.stringify({ query: q ?? query, tax_year_id: taxYearId }),
      });
      setAns(res);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <PageHeader title="Official-Source Tax Knowledge Assistant" badge="Local RAG • Zero Hallucinated Math" subtitle="Every response cites verified official government URLs. Authoritative calculations always come from the deterministic Decimal engine." />
      <Notice>No client documents are ever sent to external AI services. This assistant retrieves directly from TaxLedger&apos;s verified rule registry.</Notice>
      <div className="tl-card p-5 space-y-4">
        <div className="flex gap-2">
          <input className="tl-input flex-1" value={query} onChange={(e) => setQuery(e.target.value)} onKeyDown={(e) => e.key === "Enter" && ask()} placeholder="Ask about slabs, 87A/156 rebate, capital gains, 44AD/44ADA, or deadlines…" />
          <button onClick={() => ask()} disabled={loading} className="tl-btn-primary"><Send className="h-4 w-4" /> Ask</button>
        </div>
        <div className="flex flex-wrap gap-2">
          {[
            "New regime slabs TY 2026-27",
            "Sec 87A / 156 rebate threshold",
            "Capital gains & real estate indexation",
            "Presumptive taxation 44AD / 44ADA / Sec 58",
            "Advance tax & ITR filing deadlines",
          ].map((p) => (
            <button key={p} onClick={() => { setQuery(p); ask(p); }} className="rounded-full border border-[var(--border)] bg-[var(--surface-muted)] px-3 py-1 text-[11px] font-medium hover:border-emerald-500">{p}</button>
          ))}
        </div>
      </div>

      {ans && (
        <div className="tl-card p-6 space-y-4">
          <div className="flex items-center gap-2 text-emerald-600 text-xs font-bold uppercase tracking-wider"><BookOpenCheck className="h-4 w-4" /> {ans.legislation} • {ans.tax_year_id}</div>
          <p className="text-sm leading-relaxed text-slate-800 dark:text-slate-100">{ans.answer}</p>
          {ans.matched_sections?.length > 0 && (
            <div className="border-t border-[var(--border)] pt-3">
              <div className="text-xs font-bold mb-2">Matched Statutory Sections (1961 ↔ 2025)</div>
              <div className="flex flex-wrap gap-2">
                {ans.matched_sections.map((s: any) => (
                  <span key={s.key} className="rounded-lg bg-slate-100 dark:bg-slate-800 px-2.5 py-1 text-[11px] font-medium">{s.title}: <strong>{s.act_1961}</strong> → <strong className="text-emerald-600">{s.act_2025}</strong></span>
                ))}
              </div>
            </div>
          )}
          <div className="border-t border-[var(--border)] pt-3">
            <div className="text-xs font-bold mb-2">Official Government Citations</div>
            <div className="flex flex-wrap gap-3">
              {ans.citations?.map((c: any) => (
                <a key={c.url} href={c.url} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 text-xs font-semibold text-emerald-600 hover:underline">{c.title} <ExternalLink className="h-3 w-3" /></a>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}