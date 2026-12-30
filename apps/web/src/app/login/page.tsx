"use client";

import React, { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { LogIn, ShieldCheck } from "lucide-react";
import { apiFetch, saveAuth } from "@/lib/api";
import { Notice, PageHeader } from "@/components/ui";
import { useTax } from "@/components/TaxContext";

export default function LoginPage() {
  const router = useRouter();
  const { setUser } = useTax();
  const [email, setEmail] = useState("ca@taxledger.demo");
  const [password, setPassword] = useState("Demo1234!");
  const [demos, setDemos] = useState<any[]>([]);
  const [err, setErr] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    apiFetch("/api/auth/demo-accounts").then(setDemos).catch(() => {});
  }, []);

  const signIn = async (eEmail?: string, ePw?: string) => {
    setLoading(true);
    setErr("");
    try {
      const res = await apiFetch("/api/auth/login", {
        method: "POST",
        body: JSON.stringify({ email: eEmail ?? email, password: ePw ?? password }),
      });
      saveAuth(res.access_token, res.user);
      setUser(res.user);
      router.push("/");
    } catch (e: any) {
      setErr(e.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <PageHeader title="Authentication & RBAC Demo Roles" badge="JWT • Tenant Isolated" subtitle="Test role-based access control and strict firm-level client isolation across isolated CA firms" />
      {err && <Notice kind="warn">{err}</Notice>}
      <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
        <div className="tl-card p-6 space-y-4">
          <h2 className="text-sm font-bold flex items-center gap-2"><ShieldCheck className="h-4 w-4 text-emerald-600" /> Sign In</h2>
          <label className="block"><span className="text-xs font-medium mb-1 block">Email</span><input className="tl-input" value={email} onChange={(e) => setEmail(e.target.value)} /></label>
          <label className="block"><span className="text-xs font-medium mb-1 block">Password</span><input type="password" className="tl-input" value={password} onChange={(e) => setPassword(e.target.value)} /></label>
          <button onClick={() => signIn()} disabled={loading} className="tl-btn-primary w-full justify-center"><LogIn className="h-4 w-4" /> {loading ? "Signing in…" : "Sign In"}</button>
          <p className="text-[11px] text-slate-500">Synthetic demo accounts only. FIRM-001 and FIRM-002 are strictly isolated.</p>
        </div>
        <div className="tl-card p-5 space-y-2.5">
          <h2 className="text-sm font-bold mb-2">One-Click Demo Role Switcher</h2>
          {demos.map((d) => (
            <button key={d.email} onClick={() => signIn(d.email, d.demo_password_hint)} className="flex w-full items-center justify-between rounded-xl border border-[var(--border)] p-3 text-left transition hover:border-emerald-500 hover:bg-emerald-50/40 dark:hover:bg-emerald-950/30">
              <div><div className="text-xs font-semibold">{d.full_name}</div><div className="text-[11px] text-slate-500">{d.email}</div></div>
              <span className="rounded bg-slate-100 dark:bg-slate-800 px-2 py-0.5 text-[10px] font-bold uppercase text-emerald-700 dark:text-emerald-400">{d.firm_id}</span>
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}