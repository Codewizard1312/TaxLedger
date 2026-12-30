"use client";

import React, { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
  BarChart3, BookOpenCheck, Briefcase, Building2, Calculator, CalendarClock,
  CalendarDays, ChevronRight, ClipboardCheck, Coins, Download, FileScan,
  GitCompare, Home, Kanban, Layers, LayoutDashboard, LogIn, LogOut, Menu,
  Moon, Receipt, Scale, Search, Settings2, ShieldCheck, Sliders, Sparkles,
  Sun, TrendingUp, UserCircle, Users, X,
} from "lucide-react";
import { ALL_NAV_ITEMS, NAV_GROUPS } from "@/lib/nav";
import { TAX_YEAR_OPTIONS } from "@/lib/format";
import { useTax } from "./TaxContext";

const ICONS: Record<string, React.ComponentType<{ className?: string }>> = {
  LayoutDashboard, Calculator, Sliders, Scale, UserCircle, Briefcase, Home,
  Building2, TrendingUp, Coins, ShieldCheck, Receipt, GitCompare, CalendarClock,
  FileScan, ClipboardCheck, Layers, Kanban, Sparkles, Users, CalendarDays,
  BarChart3, Download, Settings2, BookOpenCheck,
};

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const { taxYearId, setTaxYearId, dark, toggleDark, user, logout } = useTax();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [cmdOpen, setCmdOpen] = useState(false);
  const [cmdQuery, setCmdQuery] = useState("");

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setCmdOpen((v) => !v);
      } else if (e.key === "Escape") {
        setCmdOpen(false);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  const currentNav = useMemo(
    () => ALL_NAV_ITEMS.find((i) => i.href === pathname) ?? { label: "Sign In", href: pathname },
    [pathname]
  );

  const filteredCmd = useMemo(() => {
    const q = cmdQuery.trim().toLowerCase();
    if (!q) return ALL_NAV_ITEMS;
    return ALL_NAV_ITEMS.filter(
      (i) => i.label.toLowerCase().includes(q) || i.href.toLowerCase().includes(q)
    );
  }, [cmdQuery]);

  const activeYear = TAX_YEAR_OPTIONS.find((y) => y.id === taxYearId) ?? TAX_YEAR_OPTIONS[0];

  const SidebarBody = (
    <div className="flex h-full flex-col bg-[#0B1220] text-slate-300">
      <div className="flex h-16 items-center justify-between border-b border-slate-800/80 px-5">
        <Link href="/" className="flex items-center gap-2.5" onClick={() => setMobileOpen(false)}>
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-gradient-to-br from-emerald-400 to-emerald-600 text-sm font-black text-slate-950 shadow-lg shadow-emerald-500/20">
            TL
          </div>
          <div className="leading-tight">
            <div className="text-[15px] font-bold tracking-tight text-white">TaxLedger</div>
            <div className="text-[10px] font-medium uppercase tracking-widest text-emerald-400">
              Enterprise Tax
            </div>
          </div>
        </Link>
        <button
          onClick={() => setMobileOpen(false)}
          className="rounded-lg p-1 text-slate-400 hover:bg-slate-800 lg:hidden"
          aria-label="Close navigation"
        >
          <X className="h-5 w-5" />
        </button>
      </div>

      <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-5">
        {NAV_GROUPS.map((group) => (
          <div key={group.title}>
            <div className="mb-1.5 px-2.5 text-[10px] font-semibold uppercase tracking-widest text-slate-500">
              {group.title}
            </div>
            <div className="space-y-0.5">
              {group.items.map((item) => {
                const Icon = ICONS[item.icon] ?? LayoutDashboard;
                const active = pathname === item.href;
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    onClick={() => setMobileOpen(false)}
                    className={`flex items-center justify-between rounded-lg px-2.5 py-2 text-[13px] font-medium transition ${
                      active
                        ? "bg-emerald-600 text-white shadow-sm shadow-emerald-900/40"
                        : "text-slate-300 hover:bg-slate-800/70 hover:text-white"
                    }`}
                  >
                    <span className="flex items-center gap-2.5 truncate">
                      <Icon className="h-4 w-4 shrink-0 opacity-90" />
                      <span className="truncate">{item.label}</span>
                    </span>
                    {item.badge && (
                      <span
                        className={`rounded px-1.5 py-0.5 text-[9px] font-bold uppercase ${
                          active ? "bg-emerald-500 text-white" : "bg-slate-800 text-emerald-400"
                        }`}
                      >
                        {item.badge}
                      </span>
                    )}
                  </Link>
                );
              })}
            </div>
          </div>
        ))}
      </nav>

      <div className="border-t border-slate-800/80 p-3">
        {user ? (
          <div className="flex items-center justify-between gap-2 rounded-xl bg-slate-900/90 p-2.5">
            <div className="min-w-0">
              <div className="truncate text-xs font-semibold text-white">{user.full_name}</div>
              <div className="truncate text-[10px] text-emerald-400">
                {user.role.replace("_", " ").toUpperCase()} • {user.firm_id}
              </div>
            </div>
            <button
              onClick={logout}
              title="Sign out"
              className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-800 hover:text-white"
            >
              <LogOut className="h-4 w-4" />
            </button>
          </div>
        ) : (
          <Link
            href="/login"
            className="flex items-center justify-center gap-2 rounded-xl bg-slate-800/90 px-3 py-2 text-xs font-semibold text-white transition hover:bg-emerald-600"
          >
            <LogIn className="h-4 w-4" />
            Sign In / Switch Demo Role
          </Link>
        )}
      </div>
    </div>
  );

  return (
    <div className="flex min-h-screen">
      {/* Desktop Sidebar */}
      <aside className="hidden w-[252px] shrink-0 lg:sticky lg:top-0 lg:block lg:h-screen">
        {SidebarBody}
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 flex lg:hidden">
          <div className="fixed inset-0 bg-slate-950/60 backdrop-blur-xs" onClick={() => setMobileOpen(false)} />
          <aside className="relative z-10 w-[264px] max-w-[85vw]">{SidebarBody}</aside>
        </div>
      )}

      {/* Main Content */}
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-30 flex h-16 items-center justify-between gap-3 border-b border-[var(--border)] bg-[var(--surface)]/90 px-4 backdrop-blur-md sm:px-6">
          <div className="flex min-w-0 items-center gap-3">
            <button
              onClick={() => setMobileOpen(true)}
              className="rounded-lg border border-[var(--border)] p-1.5 text-slate-600 hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-800 lg:hidden"
              aria-label="Open navigation"
            >
              <Menu className="h-5 w-5" />
            </button>
            <div className="hidden items-center gap-1.5 text-xs text-slate-500 sm:flex">
              <Link href="/" className="hover:text-emerald-600">TaxLedger</Link>
              <ChevronRight className="h-3.5 w-3.5" />
              <span className="font-semibold text-slate-900 dark:text-slate-100 truncate">{currentNav.label}</span>
            </div>
          </div>

          <div className="flex items-center gap-2 sm:gap-2.5">
            <button
              onClick={() => setCmdOpen(true)}
              className="hidden items-center gap-2 rounded-lg border border-[var(--border)] bg-[var(--surface-muted)] px-3 py-1.5 text-xs text-slate-500 transition hover:border-emerald-500/40 md:flex"
            >
              <Search className="h-3.5 w-3.5" />
              <span>Jump to module…</span>
              <kbd className="rounded bg-[var(--surface)] px-1.5 py-0.5 text-[10px] font-semibold">Ctrl K</kbd>
            </button>

            <select
              value={taxYearId}
              onChange={(e) => setTaxYearId(e.target.value)}
              aria-label="Select Tax Year"
              className="rounded-lg border border-[var(--border)] bg-[var(--surface)] px-2.5 py-1.5 text-xs font-semibold text-slate-800 outline-none focus:border-emerald-600 dark:text-slate-100"
            >
              {TAX_YEAR_OPTIONS.map((y) => (
                <option key={y.id} value={y.id}>
                  {y.label}
                </option>
              ))}
            </select>

            <span className="hidden rounded-full bg-amber-50 px-2.5 py-1 text-[10px] font-bold uppercase tracking-wider text-amber-700 ring-1 ring-amber-200 dark:bg-amber-950/50 dark:text-amber-300 dark:ring-amber-900 xl:inline-flex">
              Demo • Synthetic Data
            </span>

            <button
              onClick={toggleDark}
              className="rounded-lg border border-[var(--border)] p-1.5 text-slate-600 hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-800"
              aria-label="Toggle theme"
            >
              {dark ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
            </button>
          </div>
        </header>

        <main className="mx-auto w-full max-w-[1440px] flex-1 px-4 py-6 sm:px-6 lg:px-8">
          {children}
        </main>

        <footer className="border-t border-[var(--border)] bg-[var(--surface)] px-6 py-3 text-[11px] text-slate-500 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-1">
          <span>
            <strong>TaxLedger</strong> — Independent educational & portfolio project. Not affiliated with or endorsed by the Income Tax Department.
          </span>
          <span>
            Active legislation: <strong>{activeYear.act}</strong> • Demo synthetic data only
          </span>
        </footer>
      </div>

      {/* Command Palette */}
      {cmdOpen && (
        <div className="fixed inset-0 z-50 flex items-start justify-center bg-slate-950/60 p-4 pt-20 backdrop-blur-xs" onClick={() => setCmdOpen(false)}>
          <div
            className="w-full max-w-lg overflow-hidden rounded-2xl border border-[var(--border)] bg-[var(--surface)] shadow-2xl"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center gap-2 border-b border-[var(--border)] px-4 py-3">
              <Search className="h-4 w-4 text-slate-400" />
              <input
                autoFocus
                value={cmdQuery}
                onChange={(e) => setCmdQuery(e.target.value)}
                placeholder="Search any of 25 TaxLedger modules…"
                className="w-full bg-transparent text-sm outline-none"
              />
              <button onClick={() => setCmdOpen(false)} className="text-xs text-slate-400">ESC</button>
            </div>
            <div className="max-h-72 overflow-y-auto p-2">
              {filteredCmd.map((item) => {
                const Icon = ICONS[item.icon] ?? LayoutDashboard;
                return (
                  <button
                    key={item.href}
                    onClick={() => {
                      router.push(item.href);
                      setCmdOpen(false);
                      setCmdQuery("");
                    }}
                    className="flex w-full items-center gap-3 rounded-lg px-3 py-2 text-left text-sm hover:bg-emerald-50 hover:text-emerald-700 dark:hover:bg-emerald-950/40 dark:hover:text-emerald-300"
                  >
                    <Icon className="h-4 w-4 opacity-70" />
                    <span className="flex-1 font-medium">{item.label}</span>
                    <span className="text-[11px] text-slate-400">{item.href}</span>
                  </button>
                );
              })}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}