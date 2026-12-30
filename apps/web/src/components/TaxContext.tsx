"use client";

import React, { createContext, useContext, useEffect, useState } from "react";
import { AuthUser, getStoredUser, clearAuth } from "@/lib/api";

export interface TaxDraft {
  tax_year_id: string;
  regime: "new" | "old";
  age: number;
  category: "individual" | "senior" | "super_senior" | "huf";
  residential_status: "resident" | "rnor" | "nri";
  employer_type: "private" | "govt";
  has_business_income: boolean;
  gross_salary: number;
  house_property_income: number;
  business_income: number;
  stcg_111a: number;
  ltcg_112a: number;
  ltcg_112: number;
  vda_income: number;
  other_income: number;
  sec_80c: number;
  sec_80ccd_1b: number;
  sec_80ccd_2: number;
  sec_80d_self: number;
  sec_80d_parents: number;
  sec_80e: number;
  sec_80g: number;
  sec_80tta: number;
  tds: number;
  tcs: number;
  advance_tax_paid: number;
}

const DEFAULT_DRAFT: TaxDraft = {
  tax_year_id: "TY2026-27",
  regime: "new",
  age: 32,
  category: "individual",
  residential_status: "resident",
  employer_type: "private",
  has_business_income: false,
  gross_salary: 1850000,
  house_property_income: 0,
  business_income: 0,
  stcg_111a: 50000,
  ltcg_112a: 180000,
  ltcg_112: 0,
  vda_income: 0,
  other_income: 42000,
  sec_80c: 150000,
  sec_80ccd_1b: 50000,
  sec_80ccd_2: 0,
  sec_80d_self: 25000,
  sec_80d_parents: 25000,
  sec_80e: 0,
  sec_80g: 0,
  sec_80tta: 10000,
  tds: 165000,
  tcs: 0,
  advance_tax_paid: 20000,
};

interface TaxContextValue {
  taxYearId: string;
  setTaxYearId: (id: string) => void;
  draft: TaxDraft;
  updateDraft: (patch: Partial<TaxDraft>) => void;
  dark: boolean;
  toggleDark: () => void;
  user: AuthUser | null;
  setUser: (u: AuthUser | null) => void;
  logout: () => void;
  toApiPayload: (override?: Partial<TaxDraft>) => Record<string, any>;
}

const TaxContext = createContext<TaxContextValue | null>(null);

export function TaxProvider({ children }: { children: React.ReactNode }) {
  const [taxYearId, setTaxYearIdState] = useState("TY2026-27");
  const [draft, setDraft] = useState<TaxDraft>(DEFAULT_DRAFT);
  const [dark, setDark] = useState(false);
  const [user, setUser] = useState<AuthUser | null>(null);

  useEffect(() => {
    setUser(getStoredUser());
    try {
      const savedDark = window.localStorage.getItem("taxledger_dark") === "1";
      setDark(savedDark);
      document.documentElement.classList.toggle("dark", savedDark);
      const savedDraft = window.localStorage.getItem("taxledger_draft");
      if (savedDraft) setDraft((prev) => ({ ...prev, ...JSON.parse(savedDraft) }));
    } catch {
      /* ignore */
    }
  }, []);

  const setTaxYearId = (id: string) => {
    setTaxYearIdState(id);
    setDraft((prev) => ({ ...prev, tax_year_id: id }));
  };

  const updateDraft = (patch: Partial<TaxDraft>) => {
    setDraft((prev) => {
      const next = { ...prev, ...patch };
      try {
        window.localStorage.setItem("taxledger_draft", JSON.stringify(next));
      } catch {
        /* ignore */
      }
      return next;
    });
  };

  const toggleDark = () => {
    setDark((prev) => {
      const next = !prev;
      document.documentElement.classList.toggle("dark", next);
      window.localStorage.setItem("taxledger_dark", next ? "1" : "0");
      return next;
    });
  };

  const logout = () => {
    clearAuth();
    setUser(null);
  };

  const toApiPayload = (override?: Partial<TaxDraft>) => {
    const d = { ...draft, ...override };
    return {
      tax_year_id: d.tax_year_id,
      regime: d.regime,
      age: d.age,
      category: d.category,
      residential_status: d.residential_status,
      employer_type: d.employer_type,
      has_business_income: d.has_business_income,
      gross_salary: d.gross_salary,
      house_property_income: d.house_property_income,
      business_income: d.business_income,
      stcg_111a: d.stcg_111a,
      ltcg_112a: d.ltcg_112a,
      ltcg_112: d.ltcg_112,
      vda_income: d.vda_income,
      other_income: d.other_income,
      deductions: {
        sec_80c: d.sec_80c,
        sec_80ccd_1b: d.sec_80ccd_1b,
        sec_80ccd_2: d.sec_80ccd_2,
        sec_80d_self: d.sec_80d_self,
        sec_80d_parents: d.sec_80d_parents,
        sec_80e: d.sec_80e,
        sec_80g: d.sec_80g,
        sec_80tta: d.sec_80tta,
      },
      payments: {
        tds: d.tds,
        tcs: d.tcs,
        advance_tax_q1: Math.round(d.advance_tax_paid * 0.15),
        advance_tax_q2: Math.round(d.advance_tax_paid * 0.3),
        advance_tax_q3: Math.round(d.advance_tax_paid * 0.3),
        advance_tax_q4: Math.round(d.advance_tax_paid * 0.25),
      },
    };
  };

  return (
    <TaxContext.Provider
      value={{ taxYearId, setTaxYearId, draft, updateDraft, dark, toggleDark, user, setUser, logout, toApiPayload }}
    >
      {children}
    </TaxContext.Provider>
  );
}

export function useTax() {
  const ctx = useContext(TaxContext);
  if (!ctx) throw new Error("useTax must be used inside TaxProvider");
  return ctx;
}