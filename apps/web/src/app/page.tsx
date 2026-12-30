"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  Area, AreaChart, Bar, BarChart, CartesianGrid, Cell, Pie, PieChart,
  ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";
import {
  ArrowUpRight, Calculator, CalendarDays, CheckCircle2, Clock, FileScan,
  Scale, TrendingUp, Users, Wallet,
} from "lucide-react";
import { apiFetch } from "@/lib/api";
import { formatCompactINR, formatINR, TAX_YEAR_OPTIONS } from "@/lib/format";
import { Notice, PageHeader, StatCard } from "@/components/ui";
import { useTax } from "@/components/TaxContext";

const PIE_COLORS = ["#059669", "#0F172A"];

export default function ExecutiveOverview() {
  const { taxYearId } = useTax();
  const [data, setData] = useState<any>(null);
  const [deadlines, setDeadlines] = useState<any[]>([]);
  const [err, setErr] = useState("");

  useEffect(() => {
    apiFetch("/api/analytics/overview").then(setData).catch((e) => setErr(e.message));
    apiFetch(`/api/compliance/deadlines?tax_year_id=${taxYearId}`)
      .then((d) => setDeadlines(d.deadlines || []))
      .catch(() => {});
  }, [taxYearId]);

  const k = data?.kpis;
  const activeYr = TAX_YEAR_OPTIONS.find((y) => y.id === taxYearId);

  return (
    <div className="space-y-6">
      <PageHeader
        title="Executive Overview"
        badge={activeYr?.short}
        subtitle={`CA practice command center • ${activeYr?.act ?? "Income-tax Act, 2025"} • Real-time deterministic metrics`}
        actions={
          <>
            <Link href="/calculator" className="tl-btn-secondary">
              <Calculator className="h-4 w-4" /> Quick Calculator
            </Link>
            <Link href="/itr/workspace" className="tl-btn-primary">
              <ArrowUpRight className="h-4 w-4" /> Open ITR Workspace
            </Link>
          </>
        }
      />

      {err && <Notice kind="warn">Backend API connecting ({err}). Start FastAPI or check NEXT_PUBLIC_API_URL.</Notice>}

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Total Clients" value={k ? String(k.total_clients) : "—"} sub={data ? `Isolated workspace: ${data.firm_id}` : "Loading…"} icon={<Users className="h-4 w-4" />} />
        <StatCard label="Pending Returns" value={k ? String(k.pending_returns) : "—"} sub={k ? `${k.filed_returns} filed • Avg ${k.avg_completion_pct}% done` : "Loading…"} icon={<Clock className="h-4 w-4" />} tone="amber" />
        <StatCard label="Estimated Tax Liability" value={k ? formatCompactINR(k.est_tax_liability) : "—"} sub="Across active client portfolio" icon={<TrendingUp className="h-4 w-4" />} />
        <StatCard label="Fees Collected" value={k ? formatCompactINR(k.collected_fees) : "—"} sub={k ? `of ${formatCompactINR(k.total_fees)} billed • Refunds ${formatCompactINR(k.est_refunds)}` : "Loading…"} icon={<Wallet className="h-4 w-4" />} tone="emerald" />
      </div>

      <div className="grid grid-cols-1 gap-5 lg:grid-cols-3">
        <div className="tl-card p-5 lg:col-span-2">
          <div className="mb-4 flex items-center justify-between">
            <div>
              <h2 className="text-sm font-bold">Monthly Practice Revenue & Collections</h2>
              <p className="text-xs text-slate-500">Billed vs collected fees (INR)</p>
            </div>
            <span className="rounded-full bg-emerald-50 px-2.5 py-0.5 text-[11px] font-semibold text-emerald-700 dark:bg-emerald-950/60 dark:text-emerald-300">Demo Series</span>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={data?.monthly_revenue || []}>
                <defs>
                  <linearGradient id="gCol" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#059669" stopOpacity={0.28} />
                    <stop offset="95%" stopColor="#059669" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.2)" />
                <XAxis dataKey="month" fontSize={12} />
                <YAxis fontSize={12} tickFormatter={(v) => `₹${v / 1000}k`} />
                <Tooltip formatter={(v: any) => formatINR(v)} />
                <Area type="monotone" dataKey="billed" stroke="#0F172A" fill="transparent" strokeWidth={2} name="Billed" />
                <Area type="monotone" dataKey="collected" stroke="#059669" fill="url(#gCol)" strokeWidth={2.5} name="Collected" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="tl-card p-5">
          <h2 className="text-sm font-bold">Tax Regime Distribution</h2>
          <p className="text-xs text-slate-500 mb-3">Client elections across New vs Old</p>
          <div className="h-52">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={data?.regime_distribution || []} dataKey="value" nameKey="name" innerRadius={52} outerRadius={78} paddingAngle={4}>
                  {(data?.regime_distribution || []).map((_: any, i: number) => (
                    <Cell key={i} fill={PIE_COLORS[i % PIE_COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
          <div className="mt-2 flex justify-center gap-5 text-xs font-medium">
            <span className="flex items-center gap-1.5"><span className="h-2.5 w-2.5 rounded-full bg-emerald-600" /> New Regime</span>
            <span className="flex items-center gap-1.5"><span className="h-2.5 w-2.5 rounded-full bg-slate-900 dark:bg-slate-400" /> Old Regime</span>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-5 lg:grid-cols-3">
        <div className="tl-card p-5 lg:col-span-2">
          <div className="mb-4 flex items-center justify-between">
            <div>
              <h2 className="text-sm font-bold">ITR Form Distribution</h2>
              <p className="text-xs text-slate-500">Active filings by return type</p>
            </div>
            <Link href="/returns" className="text-xs font-semibold text-emerald-600 hover:underline">View Pipeline →</Link>
          </div>
          <div className="h-56">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data?.form_distribution || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.2)" />
                <XAxis dataKey="form" fontSize={12} />
                <YAxis fontSize={12} allowDecimals={false} />
                <Tooltip />
                <Bar dataKey="count" fill="#059669" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="tl-card p-5">
          <div className="mb-3 flex items-center justify-between">
            <h2 className="text-sm font-bold">Upcoming Statutory Dates</h2>
            <Link href="/compliance" className="text-xs font-semibold text-emerald-600 hover:underline">Calendar</Link>
          </div>
          <div className="space-y-2.5">
            {deadlines.slice(0, 5).map((d) => (
              <div key={d.id} className="flex items-start justify-between gap-2 rounded-lg border border-[var(--border)] p-2.5">
                <div className="min-w-0">
                  <div className="truncate text-xs font-semibold">{d.title}</div>
                  <div className="text-[11px] text-slate-500">{d.category}</div>
                </div>
                <span className="shrink-0 rounded bg-slate-100 px-2 py-0.5 text-[11px] font-semibold tabular-nums dark:bg-slate-800">{d.date}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {[
          { href: "/compare", title: "Compare Old vs New", desc: "Break-even deduction & slab delta", icon: Scale },
          { href: "/documents", title: "Upload Form 16 / PDF", desc: "PyMuPDF extraction + human review", icon: FileScan },
          { href: "/itr/eligibility", title: "Check ITR Form", desc: "Deterministic ITR-1/2/3/4 wizard", icon: CheckCircle2 },
          { href: "/compliance", title: "Export .ics Calendar", desc: "Year-specific statutory reminders", icon: CalendarDays },
        ].map((q) => (
          <Link key={q.href} href={q.href} className="tl-card flex items-start gap-3 p-4 transition hover:border-emerald-500/50 hover:shadow-md">
            <div className="rounded-lg bg-emerald-50 p-2 text-emerald-600 dark:bg-emerald-950/60 dark:text-emerald-400">
              <q.icon className="h-4 w-4" />
            </div>
            <div>
              <div className="text-sm font-semibold">{q.title}</div>
              <div className="text-xs text-slate-500 mt-0.5">{q.desc}</div>
            </div>
          </Link>
        ))}
      </div>
    </div>
  );
}