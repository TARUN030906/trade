"use client";

import React, { useState } from "react";
import { FileSpreadsheet, Percent, Coins, Library } from "lucide-react";

interface FinancialStatementViewerProps {
    statements: {
        income_statement: Array<Record<string, any>>;
        balance_sheet: Array<Record<string, any>>;
        cash_flow: Array<Record<string, any>>;
    };
}

export function FinancialStatementViewer({ statements }: FinancialStatementViewerProps) {
    const [activeTab, setActiveTab] = useState<"income" | "balance" | "cashflow">("income");

    if (!statements) {
        return (
            <div className="rounded-2xl border border-zinc-808 bg-zinc-950/20 p-6 backdrop-blur-md text-zinc-550 text-center text-xs">
                Loading historical statements data...
            </div>
        );
    }

    const periods = statements.income_statement.map((s) => s.period);

    const renderIncomeStatement = () => {
        const rows = [
            { label: "Revenue (Sales)", key: "revenue" },
            { label: "Operating Profit (EBITDA)", key: "ebitda" },
            { label: "EBIT", key: "ebit" },
            { label: "Finance Costs (Interest)", key: "interest_expense" },
            { label: "Tax Expense", key: "tax_expense" },
            { label: "Net Profit (PAT)", key: "net_income" },
            { label: "Earnings Per Share (EPS)", key: "eps", isFloat: true }
        ];

        return (
            <table className="w-full text-left text-xs font-mono">
                <thead>
                    <tr className="border-b border-zinc-900 text-zinc-500">
                        <th className="py-2.5 font-sans font-semibold">Line Item (₹ in Cr)</th>
                        {periods.map((p) => (
                            <th key={p} className="py-2.5 text-right">{p}</th>
                        ))}
                    </tr>
                </thead>
                <tbody className="divide-y divide-zinc-900/40 text-zinc-300">
                    {rows.map((row) => (
                        <tr key={row.key} className="hover:bg-zinc-900/10">
                            <td className="py-2.5 font-sans text-zinc-400">{row.label}</td>
                            {statements.income_statement.map((s) => {
                                const val = s[row.key] ?? 0;
                                return (
                                    <td key={s.period} className="py-2.5 text-right font-bold">
                                        {row.isFloat ? val.toFixed(2) : (val / 10).toFixed(1)}
                                    </td>
                                );
                            })}
                        </tr>
                    ))}
                </tbody>
            </table>
        );
    };

    const renderBalanceSheet = () => {
        const rows = [
            { label: "Total Assets", key: "total_assets" },
            { label: "Cash & Equivalents", key: "cash_and_equivalents" },
            { label: "Current Assets", key: "current_assets" },
            { label: "Inventories", key: "inventory" },
            { label: "Trade Receivables", key: "receivables" },
            { label: "Total Liabilities", key: "total_liabilities" },
            { label: "Current Liabilities", key: "current_liabilities" },
            { label: "Total Borrowings (Debt)", key: "total_debt" },
            { label: "Shareholders Equity", key: "shareholders_equity" }
        ];

        return (
            <table className="w-full text-left text-xs font-mono">
                <thead>
                    <tr className="border-b border-zinc-900 text-zinc-500">
                        <th className="py-2.5 font-sans font-semibold">Line Item (₹ in Cr)</th>
                        {periods.map((p) => (
                            <th key={p} className="py-2.5 text-right">{p}</th>
                        ))}
                    </tr>
                </thead>
                <tbody className="divide-y divide-zinc-900/40 text-zinc-300">
                    {rows.map((row) => (
                        <tr key={row.key} className="hover:bg-zinc-900/10">
                            <td className="py-2.5 font-sans text-zinc-400">{row.label}</td>
                            {statements.balance_sheet.map((s) => {
                                const val = s[row.key] ?? 0;
                                return (
                                    <td key={s.period} className="py-2.5 text-right font-bold">
                                        {(val / 10).toFixed(1)}
                                    </td>
                                );
                            })}
                        </tr>
                    ))}
                </tbody>
            </table>
        );
    };

    const renderCashFlow = () => {
        const rows = [
            { label: "Cash from Operating (OCF)", key: "operating_cash_flow" },
            { label: "Capital Expenditures (Capex)", key: "capital_expenditures" },
            { label: "Free Cash Flow (FCF)", key: "free_cash_flow" },
            { label: "Dividends Distributed", key: "dividend_paid" }
        ];

        return (
            <table className="w-full text-left text-xs font-mono">
                <thead>
                    <tr className="border-b border-zinc-900 text-zinc-500">
                        <th className="py-2.5 font-sans font-semibold">Line Item (₹ in Cr)</th>
                        {periods.map((p) => (
                            <th key={p} className="py-2.5 text-right">{p}</th>
                        ))}
                    </tr>
                </thead>
                <tbody className="divide-y divide-zinc-900/40 text-zinc-300">
                    {rows.map((row) => (
                        <tr key={row.key} className="hover:bg-zinc-900/10">
                            <td className="py-2.5 font-sans text-zinc-400">{row.label}</td>
                            {statements.cash_flow.map((s) => {
                                const val = s[row.key] ?? 0;
                                return (
                                    <td key={s.period} className="py-2.5 text-right font-bold">
                                        {(val / 10).toFixed(1)}
                                    </td>
                                );
                            })}
                        </tr>
                    ))}
                </tbody>
            </table>
        );
    };

    return (
        <div className="rounded-2xl border border-zinc-808 bg-zinc-950/20 p-6 backdrop-blur-md">
            <div className="flex sm:flex-row flex-col justify-between items-center gap-4 border-b border-zinc-900 pb-4 mb-4">
                <h3 className="text-xs font-bold text-emerald-450 uppercase tracking-widest flex items-center gap-2">
                    <FileSpreadsheet className="h-4 w-4 text-emerald-400" />
                    <span>Statement Auditor</span>
                </h3>

                {/* Navigation Tabs */}
                <div className="flex bg-zinc-900/50 p-1 border border-zinc-900 rounded-xl">
                    <button
                        onClick={() => setActiveTab("income")}
                        className={`px-3 py-1.5 text-[10px] uppercase font-bold rounded-lg transition-all ${activeTab === "income" ? "bg-emerald-500 text-zinc-950" : "text-zinc-400 hover:text-zinc-200"
                            }`}
                    >
                        Income
                    </button>
                    <button
                        onClick={() => setActiveTab("balance")}
                        className={`px-3 py-1.5 text-[10px] uppercase font-bold rounded-lg transition-all ${activeTab === "balance" ? "bg-emerald-500 text-zinc-950" : "text-zinc-400 hover:text-zinc-200"
                            }`}
                    >
                        Balance Sheet
                    </button>
                    <button
                        onClick={() => setActiveTab("cashflow")}
                        className={`px-3 py-1.5 text-[10px] uppercase font-bold rounded-lg transition-all ${activeTab === "cashflow" ? "bg-emerald-500 text-zinc-950" : "text-zinc-400 hover:text-zinc-200"
                            }`}
                    >
                        Cash Flow
                    </button>
                </div>
            </div>

            <div className="overflow-x-auto">
                {activeTab === "income" && renderIncomeStatement()}
                {activeTab === "balance" && renderBalanceSheet()}
                {activeTab === "cashflow" && renderCashFlow()}
            </div>
        </div>
    );
}
