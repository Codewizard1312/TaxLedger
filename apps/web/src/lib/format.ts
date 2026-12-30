export function formatINR(value: number | string | undefined | null): string {
  const num = Number(value ?? 0);
  if (!Number.isFinite(num)) return "₹0";
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0,
  }).format(Math.round(num));
}

export function formatCompactINR(value: number): string {
  const abs = Math.abs(value);
  const sign = value < 0 ? "-" : "";
  if (abs >= 1e7) return `${sign}₹${(abs / 1e7).toFixed(2)} Cr`;
  if (abs >= 1e5) return `${sign}₹${(abs / 1e5).toFixed(2)} L`;
  if (abs >= 1e3) return `${sign}₹${(abs / 1e3).toFixed(1)} K`;
  return `${sign}₹${abs}`;
}

export const TAX_YEAR_OPTIONS = [
  { id: "TY2026-27", label: "TY 2026–27 (IT Act, 2025)", short: "TY 2026–27", act: "Income-tax Act, 2025" },
  { id: "FY2025-26", label: "FY 2025–26 / AY 2026–27", short: "FY 2025–26", act: "Income Tax Act, 1961" },
  { id: "FY2024-25", label: "FY 2024–25 / AY 2025–26", short: "FY 2024–25", act: "Income Tax Act, 1961" },
  { id: "FY2023-24", label: "FY 2023–24 / AY 2024–25", short: "FY 2023–24", act: "Income Tax Act, 1961" },
] as const;

export const RETURN_STAGE_COLORS: Record<string, string> = {
  "New Client": "bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-300",
  "Documents Pending": "bg-amber-50 text-amber-700 dark:bg-amber-950/50 dark:text-amber-300",
  "Documents Received": "bg-sky-50 text-sky-700 dark:bg-sky-950/50 dark:text-sky-300",
  "Data Extracted": "bg-indigo-50 text-indigo-700 dark:bg-indigo-950/50 dark:text-indigo-300",
  "Computation Complete": "bg-cyan-50 text-cyan-700 dark:bg-cyan-950/50 dark:text-cyan-300",
  "Under Review": "bg-violet-50 text-violet-700 dark:bg-violet-950/50 dark:text-violet-300",
  "Client Approval": "bg-orange-50 text-orange-700 dark:bg-orange-950/50 dark:text-orange-300",
  "Ready for Filing": "bg-teal-50 text-teal-700 dark:bg-teal-950/50 dark:text-teal-300",
  "Filed Externally": "bg-emerald-50 text-emerald-700 dark:bg-emerald-950/50 dark:text-emerald-300",
  "Verification Confirmed": "bg-emerald-100 text-emerald-800 dark:bg-emerald-900/50 dark:text-emerald-200",
};