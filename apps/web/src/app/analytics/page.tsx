"use client";

import React, { useEffect, useState } from "react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { apiFetch } from "@/lib/api";
import { formatCompactINR } from "@/lib/format";
import { PageHeader, StatCard } from "@/components/ui";

export default function AnalyticsPage() {
  const [data, setData] = useState<any>(null);
  useEffect(() => { apiFetch("/api/analytics/overview").then(setData).catch(() => {}); }, []);
  const k = data?.kpis;
  const realization = k && k.total_fees > 0 ? Math.round((k.collected_fees / k.total_fees) * 100) : 0;

  return (
    <div className="space-y-6">
      <PageHeader title="CA Firm Analytics" badge={data?.firm_id} subtitle="Practice fee realization, filing velocity, pipeline bottlenecks & tax associate workload" />
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-4">
        <StatCard label="Total Billed Fees" value={k ? formatCompactINR(k.total_fees) : "—"} />
        <StatCard label="Collected Fees" value={k ? formatCompactINR(k.collected_fees) : "—"} tone="emerald" />
        <StatCard label="Fee Realization" value={`${realization}%`} tone={realization >= 60 ? "emerald" : "amber"} />
        <StatCard label="Avg Completion" value={k ? `${k.avg_completion_pct}%` : "—"} />
      </div>
      <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
        <div className="tl-card p-5">
          <h2 className="text-sm font-bold mb-3">Tax Associate Workload</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data?.associate_workload || []} layout="vertical">
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.2)" />
                <XAxis type="number" fontSize={12} /><YAxis dataKey="name" type="category" width={115} fontSize={11} />
                <Tooltip /><Bar dataKey="clients" fill="#059669" radius={[0, 6, 6, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
        <div className="tl-card p-5">
          <h2 className="text-sm font-bold mb-3">Return Pipeline Stage Counts</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data?.status_breakdown || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.2)" />
                <XAxis dataKey="stage" fontSize={9} interval={0} angle={-28} textAnchor="end" height={60} />
                <YAxis fontSize={11} allowDecimals={false} /><Tooltip />
                <Bar dataKey="count" fill="#0F172A" radius={[5, 5, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
}