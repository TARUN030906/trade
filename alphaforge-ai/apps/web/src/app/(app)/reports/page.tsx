'use client';

import React, { useState, useEffect } from 'react';
import {
    Download, FileText, Settings, RefreshCw, BarChart2, Shield,
    Activity, Play, CheckCircle, FileJson, FileSpreadsheet, FileCode
} from 'lucide-react';
import { toast } from 'sonner';

export default function ReportsPage() {
    const [selectedType, setSelectedType] = useState<string>('performance');
    const [timeRange, setTimeRange] = useState<string>('30d');
    const [generating, setGenerating] = useState(false);
    const [report, setReport] = useState<any>(null);

    const generateReport = () => {
        setGenerating(true);
        setTimeout(() => {
            setReport({
                title: `${selectedType.replace('_', ' ').toUpperCase()} Analytics Report`,
                generated_at: new Date().toLocaleString(),
                workspace_id: "default_workspace",
                report_type: selectedType.toUpperCase(),
                time_range: timeRange,
                kpis: {
                    sharpe_ratio: selectedType === 'risk' ? 1.84 : 2.45,
                    total_return: selectedType === 'risk' ? 0.084 : 0.1584,
                    risk_level: selectedType === 'risk' ? "MODERATE" : "LOW"
                },
                sections: selectedType === 'risk' ? [
                    {
                        name: "Risk Exposure and Limits Status",
                        content: "Value at Risk (95% VaR) calculation yields 8.20% potential drawback under high volatility scenarios. System leverage conforms to 1.5x allocations. Active margin usages sit clean at 28.00% bounds."
                    },
                    {
                        name: "Limits Audit Logs",
                        content: "Assessment logs verified zero limits exclusions triggered today. Volatility metrics indexes show low trend variances."
                    }
                ] : selectedType === 'performance' ? [
                    {
                        name: "Equity Performance Summary",
                        content: "Gross profit calculations via Polars dataframes indicate absolute profit figures of $15,840.50 (+15.84% ROI). Maximum peak portfolio drawdown level reached was 4.20%."
                    },
                    {
                        name: "Execution Metrics & Quality",
                        content: "Win rate index represents 65.00% successes count. Total execution operations logged: 45 trades. Average profit factor index computed is 2.14."
                    }
                ] : [
                    {
                        name: "Market Environment & Sentiment indicators",
                        content: "Market regime confirms bullish trend expansion. Sentiment index measures +0.24 score. Implied volatility remains low, ensuring steady trend growth."
                    },
                    {
                        name: "System Performance Indicators",
                        content: "Aggregated query processing latency is below 15ms. Caching systems show 98% hit rate logs."
                    }
                ]
            });
            setGenerating(false);
            toast.success("Report compilation complete");
        }, 500);
    };

    useEffect(() => {
        generateReport();
    }, [selectedType, timeRange]);

    const handleExport = (format: string) => {
        // Formulating mock download action
        const filename = `report_${selectedType}_${timeRange}.${format}`;
        toast.success(`Exporting report details as ${format.toUpperCase()}...`);

        let content = "";
        let mimeType = "text/plain";

        if (format === 'json') {
            content = JSON.stringify(report, null, 2);
            mimeType = "application/json";
        } else if (format === 'csv') {
            content = `Metric,Value\nSharpe Ratio,${report.kpis.sharpe_ratio}\nTotal Return,${report.kpis.total_return}\nRisk Level,${report.kpis.risk_level}`;
            mimeType = "text/csv";
        } else {
            content = `# ${report.title}\nGenerated: ${report.generated_at}\n\n`;
            report.sections.forEach((s: any) => {
                content += `## ${s.name}\n${s.content}\n\n`;
            });
            mimeType = "text/markdown";
        }

        const blob = new Blob([content], { type: mimeType });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
    };

    return (
        <div className="flex flex-col h-full bg-[#09090b] text-[#fafafa] font-sans p-6 overflow-y-auto">
            {/* Header */}
            <div className="mb-8">
                <h1 className="text-3xl font-extrabold tracking-tight text-transparent bg-clip-text bg-gradient-to-r from-white via-neutral-200 to-neutral-500">
                    Report Center
                </h1>
                <p className="text-neutral-400 mt-1 text-sm">
                    Generate, compile and export clean legal & compliance analytics documents.
                </p>
            </div>

            {/* Layout Split */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 items-start">

                {/* Configuration Panel */}
                <div className="lg:col-span-1 bg-neutral-900/40 border border-neutral-850 p-5 rounded-xl space-y-6">
                    <h3 className="text-sm font-semibold tracking-wide uppercase text-neutral-400 flex items-center gap-1.5 mb-2">
                        <Settings className="h-4 w-4 text-primary" /> Report Parameters
                    </h3>

                    {/* Selector */}
                    <div className="space-y-2">
                        <label className="text-xs font-semibold text-neutral-450 text-neutral-400">Report Focus</label>
                        <select
                            value={selectedType}
                            onChange={(e) => setSelectedType(e.target.value)}
                            className="w-full bg-neutral-950 border border-neutral-800 rounded-lg py-2 px-3 text-xs text-neutral-200 focus:outline-none focus:ring-1 focus:ring-primary"
                        >
                            <option value="performance">Performance & Returns</option>
                            <option value="risk">Risk Limits Audit</option>
                            <option value="executive">Executive Summary</option>
                        </select>
                    </div>

                    {/* Timeframe */}
                    <div className="space-y-2">
                        <label className="text-xs font-semibold text-neutral-450 text-neutral-400">Historical Window</label>
                        <select
                            value={timeRange}
                            onChange={(e) => setTimeRange(e.target.value)}
                            className="w-full bg-neutral-950 border border-neutral-800 rounded-lg py-2 px-3 text-xs text-neutral-200 focus:outline-none focus:ring-1 focus:ring-primary"
                        >
                            <option value="1d">Past 24 Hours</option>
                            <option value="7d">Past 7 Days</option>
                            <option value="30d">Past 30 Days</option>
                            <option value="1y">Past 1 Year</option>
                        </select>
                    </div>

                    <button
                        onClick={generateReport}
                        disabled={generating}
                        className="w-full bg-primary hover:bg-primary/95 text-primary-foreground font-semibold text-xs py-2.5 px-4 rounded-lg flex items-center justify-center gap-2 transition-all"
                    >
                        <RefreshCw className={`h-3.5 w-3.5 ${generating ? 'animate-spin' : ''}`} />
                        {generating ? 'Compiling Datagrams...' : 'Re-compile Report'}
                    </button>
                </div>

                {/* View Panel */}
                <div className="lg:col-span-2 space-y-6">
                    {report ? (
                        <div className="bg-neutral-900/25 border border-neutral-850 rounded-xl p-6 backdrop-blur-md space-y-6">

                            {/* Headline */}
                            <div className="flex justify-between items-start border-b border-neutral-850 pb-4">
                                <div>
                                    <span className="text-[10px] uppercase bg-neutral-800 py-0.5 px-2 rounded font-semibold text-neutral-400 tracking-wider">
                                        Type: {report.report_type}
                                    </span>
                                    <h2 className="text-xl font-bold tracking-tight text-neutral-100 mt-2">{report.title}</h2>
                                    <p className="text-xs text-neutral-450 text-neutral-500 mt-0.5">Compiled: {report.generated_at}</p>
                                </div>

                                <div className="flex gap-2">
                                    <button
                                        onClick={() => handleExport('pdf')}
                                        className="p-2 border border-neutral-800 hover:bg-neutral-900 text-neutral-400 hover:text-white rounded-lg transition-all"
                                        title="Export PDF"
                                    >
                                        <FileText className="h-4 w-4" />
                                    </button>
                                    <button
                                        onClick={() => handleExport('excel')}
                                        className="p-2 border border-neutral-800 hover:bg-neutral-900 text-neutral-400 hover:text-white rounded-lg transition-all"
                                        title="Export Excel"
                                    >
                                        <FileSpreadsheet className="h-4 w-4" />
                                    </button>
                                    <button
                                        onClick={() => handleExport('json')}
                                        className="p-2 border border-neutral-800 hover:bg-neutral-900 text-neutral-400 hover:text-white rounded-lg transition-all"
                                        title="Export JSON"
                                    >
                                        <FileJson className="h-4 w-4" />
                                    </button>
                                </div>
                            </div>

                            {/* Aggregates Summary metrics */}
                            <div className="grid grid-cols-3 gap-6">
                                <div className="bg-neutral-950/40 p-4 border border-neutral-850 rounded-lg">
                                    <div className="text-[10px] text-neutral-500 uppercase tracking-widest font-semibold">Total CAGR</div>
                                    <div className="text-lg font-bold text-emerald-400 mt-1">
                                        +{(report.kpis.total_return * 100).toFixed(2)}%
                                    </div>
                                </div>
                                <div className="bg-neutral-950/40 p-4 border border-neutral-850 rounded-lg">
                                    <div className="text-[10px] text-neutral-500 uppercase tracking-widest font-semibold">Sharpe Ratio</div>
                                    <div className="text-lg font-bold text-neutral-100 mt-1">
                                        {report.kpis.sharpe_ratio}
                                    </div>
                                </div>
                                <div className="bg-neutral-950/40 p-4 border border-neutral-850 rounded-lg">
                                    <div className="text-[10px] text-neutral-500 uppercase tracking-widest font-semibold">Risk State</div>
                                    <div className="text-lg font-bold text-neutral-105 mt-1 text-primary">
                                        {report.kpis.risk_level}
                                    </div>
                                </div>
                            </div>

                            {/* Render segments */}
                            <div className="space-y-6 pt-2">
                                {report.sections.map((section: any, idx: number) => (
                                    <div key={idx} className="space-y-2">
                                        <h4 className="text-sm font-bold text-neutral-200 border-l-2 border-primary pl-2 uppercase tracking-wide">
                                            {section.name}
                                        </h4>
                                        <p className="text-xs text-neutral-400 leading-relaxed pl-3 font-normal">
                                            {section.content}
                                        </p>
                                    </div>
                                ))}
                            </div>
                        </div>
                    ) : (
                        <div className="flex h-64 border border-dashed border-neutral-850 rounded-xl items-center justify-center p-8 text-center bg-neutral-900/10">
                            <span className="text-neutral-500 text-xs">Loading report compiled details...</span>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}
