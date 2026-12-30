import type { Metadata } from "next";
import { Inter, Manrope } from "next/font/google";
import "./globals.css";
import { TaxProvider } from "@/components/TaxContext";
import { AppShell } from "@/components/AppShell";

const inter = Inter({ subsets: ["latin"], variable: "--font-inter", display: "swap" });
const manrope = Manrope({ subsets: ["latin"], variable: "--font-manrope", display: "swap" });

export const metadata: Metadata = {
  title: "TaxLedger — Enterprise Indian Taxation & CA Practice Management",
  description:
    "Independent enterprise Indian taxation, Income Tax Act 1961 & 2025 computation engine, ITR preparation workspace, document intelligence, and CA practice management platform.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={`${inter.variable} ${manrope.variable}`}>
      <body className="font-[family-name:var(--font-inter)] antialiased">
        <TaxProvider>
          <AppShell>{children}</AppShell>
        </TaxProvider>
      </body>
    </html>
  );
}