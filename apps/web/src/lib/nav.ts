export interface NavItem {
  label: string;
  href: string;
  icon: string;
  badge?: string;
}

export interface NavGroup {
  title: string;
  items: NavItem[];
}

export const NAV_GROUPS: NavGroup[] = [
  {
    title: "Overview",
    items: [
      { label: "Executive Overview", href: "/", icon: "LayoutDashboard" },
      { label: "Basic Tax Calculator", href: "/calculator", icon: "Calculator" },
      { label: "Advanced Calculator", href: "/calculator/advanced", icon: "Sliders" },
      { label: "Old vs New Regime", href: "/compare", icon: "Scale" },
    ],
  },
  {
    title: "Taxpayer & Income",
    items: [
      { label: "Taxpayer Profile", href: "/taxpayer", icon: "UserCircle" },
      { label: "Salary Income", href: "/income/salary", icon: "Briefcase" },
      { label: "House Property", href: "/income/house-property", icon: "Home" },
      { label: "Business & Profession", href: "/income/business", icon: "Building2" },
      { label: "Capital Gains", href: "/income/capital-gains", icon: "TrendingUp" },
      { label: "Other Sources", href: "/income/other", icon: "Coins" },
      { label: "Deductions & Exemptions", href: "/deductions", icon: "ShieldCheck" },
    ],
  },
  {
    title: "Reconciliation & Tax",
    items: [
      { label: "TDS & TCS Credits", href: "/reconciliation/tds", icon: "Receipt" },
      { label: "AIS & Form 26AS", href: "/reconciliation/ais", icon: "GitCompare" },
      { label: "Advance Tax", href: "/advance-tax", icon: "CalendarClock" },
      { label: "Documents & OCR", href: "/documents", icon: "FileScan" },
    ],
  },
  {
    title: "ITR Preparation",
    items: [
      { label: "ITR Form Selection", href: "/itr/eligibility", icon: "ClipboardCheck" },
      { label: "ITR Workspace", href: "/itr/workspace", icon: "Layers" },
      { label: "Return Status Tracker", href: "/returns", icon: "Kanban" },
      { label: "Tax Planning Simulator", href: "/planning", icon: "Sparkles" },
    ],
  },
  {
    title: "CA Practice & Admin",
    items: [
      { label: "Client Management", href: "/clients", icon: "Users" },
      { label: "Compliance Calendar", href: "/compliance", icon: "CalendarDays" },
      { label: "CA Firm Analytics", href: "/analytics", icon: "BarChart3" },
      { label: "Reports & Exports", href: "/reports", icon: "Download" },
      { label: "Tax Rule Admin", href: "/admin/rules", icon: "Settings2" },
      { label: "Tax Knowledge AI", href: "/assistant", icon: "BookOpenCheck", badge: "RAG" },
    ],
  },
];

export const ALL_NAV_ITEMS: NavItem[] = NAV_GROUPS.flatMap((g) => g.items);