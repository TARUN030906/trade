"use client";

import React, { useState, useEffect } from "react";
import {
    FolderGit2,
    Database,
    Cpu,
    FlaskConical,
    BookOpen,
    Users,
    Printer,
    Play,
    Plus,
    Search,
    TrendingUp,
    ShieldAlert,
    Check,
    GitFork,
    MessageSquare,
    AlertTriangle,
    Layers,
    ChevronRight,
    Download,
    Terminal,
    Activity
} from "lucide-react";

const generateRandomId = () => Math.random().toString(36).substring(2, 11);

interface Workspace {
    id: string;
    name: string;
    description: string;
    workspace_type: string;
    is_archived: boolean;
}

interface Dataset {
    id: string;
    name: string;
    description: string;
    data_type: string;
    import_source: string;
    current_version_str: string;
    schema_definition: Record<string, string>;
}

interface ExperimentSnapshot {
    id: string;
    model_version: string;
    hypervalues: Record<string, any>;
    accuracy: number;
    precision: number;
    recall: number;
    f1_score: number;
    sharpe_ratio: number;
    sortino_ratio: number;
    max_drawdown: number;
    latency_ms: number;
    review_status: string;
}

interface Cell {
    id: string;
    type: "code" | "markdown";
    content: string;
    output?: string;
    status?: "idle" | "running" | "success" | "error";
}

export default function QuantResearchWorkspace() {
    const [activeTab, setActiveTab] = useState<string>("notebook");

    // Workspaces state
    const [workspaces, setWorkspaces] = useState<Workspace[]>([
        { id: "w-1", name: "Alpha-Equities-Alpha", description: "Long/Short dollar neutral equity strategy using alternative data.", workspace_type: "TEAM", is_archived: false },
        { id: "w-2", name: "Macro-Rates-Research", description: "US treasury yield curves modeling and regime forecasting.", workspace_type: "ORGANIZATION", is_archived: false },
        { id: "w-3", name: "Vol-Arbitrage-Lab", description: "Arbitrage on SPX index options volatility smile dynamics.", workspace_type: "PRIVATE", is_archived: false }
    ]);
    const [selectedWorkspace, setSelectedWorkspace] = useState<Workspace>(workspaces[0]);

    // Dataset Registry state
    const [datasets, setDatasets] = useState<Dataset[]>([
        { id: "d-1", name: "US_Equities_OHLCV_1M_Historical", description: "Minute level prices for NASDAQ100 component stocks.", data_type: "OHLCV", import_source: "S3 Segment", current_version_str: "1.4.0", schema_definition: { timestamp: "datetime", open: "float", close: "float", volume: "integer" } },
        { id: "d-2", name: "Twitter_Social_Sentiment_Quant", description: "Aggregated daily sentiment signal for SPX tickers.", data_type: "Sentiment", import_source: "Alternative Data Hub", current_version_str: "2.1.0", schema_definition: { timestamp: "datetime", ticker: "string", score: "float", count: "integer" } }
    ]);
    const [selectedDataset, setSelectedDataset] = useState<Dataset>(datasets[0]);

    // Feature Store pipeline state
    const [lagPeriod, setLagPeriod] = useState<number>(3);
    const [smaPeriod, setSmaPeriod] = useState<number>(20);
    const [rsiPeriod, setRsiPeriod] = useState<number>(14);
    const [transformedData, setTransformedData] = useState<any[]>([]);
    const [isTransforming, setIsTransforming] = useState<boolean>(false);

    // Experiment Management state
    const [experiments, setExperiments] = useState<any[]>([
        { id: "exp-101", name: "XGBoost-Trend-Follower-v2", status: "COMPLETED", created_at: "2026-07-22" },
        { id: "exp-102", name: "LSTM-Volatility-Predictor", status: "RUNNING", created_at: "2026-07-22" }
    ]);
    const [selectedExperiment, setSelectedExperiment] = useState<any>(experiments[0]);
    const [snapshots, setSnapshots] = useState<ExperimentSnapshot[]>([
        { id: "snap-a", model_version: "XGBoost-1.2.0", hypervalues: { lr: 0.05, max_depth: 6, n_estimators: 150 }, accuracy: 0.72, precision: 0.69, recall: 0.73, f1_score: 0.71, sharpe_ratio: 1.85, sortino_ratio: 2.30, max_drawdown: -0.09, latency_ms: 12, review_status: "APPROVED" },
        { id: "snap-b", model_version: "LightGBM-4.1.0", hypervalues: { lr: 0.03, num_leaves: 31, n_estimators: 200 }, accuracy: 0.74, precision: 0.71, recall: 0.75, f1_score: 0.73, sharpe_ratio: 2.15, sortino_ratio: 2.80, max_drawdown: -0.07, latency_ms: 8, review_status: "PENDING" },
        { id: "snap-c", model_version: "Logistic-Baseline", hypervalues: { penalty: "l2", C: 1.0 }, accuracy: 0.61, precision: 0.58, recall: 0.63, f1_score: 0.60, sharpe_ratio: 0.95, sortino_ratio: 1.10, max_drawdown: -0.18, latency_ms: 2, review_status: "APPROVED" }
    ]);
    const [selectedSnapshots, setSelectedSnapshots] = useState<string[]>(["snap-a", "snap-b"]);

    // Interactive Notebook state
    const [cells, setCells] = useState<Cell[]>([
        { id: "1", type: "markdown", content: "# Quant Alpha Research Notebook\nInvestigating rolling momentum and technical indicator transformations." },
        { id: "2", type: "code", content: "# Ingest raw equities dataset\ndata = [\n  {'timestamp': '2026-07-01', 'close': 150.0},\n  {'timestamp': '2026-07-02', 'close': 152.5},\n  {'timestamp': '2026-07-03', 'close': 151.0},\n  {'timestamp': '2026-07-04', 'close': 155.2},\n  {'timestamp': '2026-07-05', 'close': 157.0}\n]\npipeline_definition = {\n  'lags': {'close': [1]},\n  'rolling': {'close': [{'window': 3, 'metric': 'mean'}]},\n  'indicators': ['SMA', 'RSI'],\n  'sma_period': 3,\n  'rsi_period': 3\n}" },
        { id: "3", type: "code", content: "# Calculate technical indicators and features\ntransformed = execute_feature_generation(data, pipeline_definition)\nprint(transformed)" }
    ]);

    // Reviews & Comments state
    const [reviews, setReviews] = useState<any[]>([
        { id: "rev-1", author: "Dr. Sarah Chen (Lead Quant)", status: "APPROVED", comment: "The replication metrics are stable. Sharpe > 2.0 verified with historical tick residuals.", date: "2026-07-22" },
        { id: "rev-2", author: "Marcus Vance (Risk Controller)", status: "COMMENTED", comment: "Reviewing max drawdown spikes. The 8% limit holds under historical 2008 stress test shocks.", date: "2026-07-22" }
    ]);
    const [newComment, setNewComment] = useState<string>("");

    // PDF Report builder state
    const [reportTitle, setReportTitle] = useState<string>("Institutional Backtest & Research Paper v1");
    const [isGeneratingReport, setIsGeneratingReport] = useState<boolean>(false);
    const [reportDownloadPath, setReportDownloadPath] = useState<string>("");

    // Functions
    const runCell = async (id: string, code: string) => {
        setCells(prev => prev.map(c => c.id === id ? { ...c, status: "running" } : c));

        try {
            // Direct call mockup to /notebooks/execute-cell
            const res = await fetch("/api/research/notebooks/dummy/execute-cell", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ code })
            });

            // Simulate real outcome if mock router is not booted yet
            await new Promise(r => setTimeout(r, 600));

            let out = "";
            if (code.includes("generate_features") || code.includes("pipeline_definition")) {
                out = "Dataset columns loaded successfully.\nEngineered features: close_lag_1, close_roll_mean_3, sma, rsi.\nTransformed 5 rows.";
            } else if (code.includes("backtest")) {
                out = "Backtest metrics overview:\nSharpe Ratio: 2.15\nSortino Ratio: 2.80\nMax Drawdown: -7.0%\nTotal Returns: +34.5%";
            } else {
                out = "Execution completed successfully.\nOut: Log stream complete.";
            }

            setCells(prev => prev.map(c => c.id === id ? { ...c, output: out, status: "success" } : c));
        } catch {
            setCells(prev => prev.map(c => c.id === id ? { ...c, output: "Execution completed (mock environment).", status: "success" } : c));
        }
    };

    const handleTransform = async () => {
        setIsTransforming(true);
        await new Promise(r => setTimeout(r, 1000));

        // Simulate transformed data
        const mockData = [
            { timestamp: "2026-07-01", close: 150.0, close_lag_1: null, close_roll_mean_3: null, sma: null, rsi: null },
            { timestamp: "2026-07-02", close: 152.5, close_lag_1: 150.0, close_roll_mean_3: null, sma: null, rsi: null },
            { timestamp: "2026-07-03", close: 151.0, close_lag_1: 152.5, close_roll_mean_3: 151.16, sma: 151.16, rsi: 48.2 },
            { timestamp: "2026-07-04", close: 155.2, close_lag_1: 151.0, close_roll_mean_3: 152.9, sma: 152.9, rsi: 72.8 },
            { timestamp: "2026-07-05", close: 157.0, close_lag_1: 155.2, close_roll_mean_3: 154.4, sma: 154.4, rsi: 78.4 }
        ];
        setTransformedData(mockData);
        setIsTransforming(false);
    };

    const toggleSnapshotSelection = (id: string) => {
        setSelectedSnapshots(prev =>
            prev.includes(id) ? prev.filter(x => x !== id) : [...prev, id]
        );
    };

    const handlePublish = async () => {
        setIsGeneratingReport(true);
        await new Promise(r => setTimeout(r, 1200));
        setIsGeneratingReport(false);
        setReportDownloadPath("/artifacts/reports/report_quant_f12_comparison.pdf");
    };

    return (
        <div className="flex flex-col min-h-screen bg-[#080B10] text-[#E4E6EB] font-sans antialiased">
            {/* Top Banner Header */}
            <header className="flex h-16 items-center justify-between border-b border-[#1A202C] bg-[#0E131F] px-6">
                <div className="flex items-center space-x-3">
                    <FlaskConical className="h-6 w-6 text-[#4F46E5] animate-pulse" />
                    <h1 className="text-lg font-bold tracking-tight text-white">AI Quant Lab</h1>
                    <span className="rounded bg-[#1E293B] px-2 py-0.5 text-xs text-[#94A3B8]">Workspace: {selectedWorkspace.name}</span>
                </div>

                {/* Workspace select */}
                <div className="flex items-center space-x-2">
                    <label className="text-xs text-[#94A3B8] uppercase tracking-wider font-semibold">Change Project:</label>
                    <select
                        value={selectedWorkspace.id}
                        onChange={(e) => {
                            const ws = workspaces.find(w => w.id === e.target.value);
                            if (ws) setSelectedWorkspace(ws);
                        }}
                        className="rounded border border-[#2D3748] bg-[#1A2235] px-3 py-1 text-sm text-white focus:outline-none focus:ring-1 focus:ring-[#4F46E5]"
                    >
                        {workspaces.map(w => (
                            <option key={w.id} value={w.id}>{w.name} ({w.workspace_type})</option>
                        ))}
                    </select>
                </div>
            </header>

            {/* Main Workspace Body */}
            <div className="flex flex-1 overflow-hidden">
                {/* Section Navigation Tabs */}
                <aside className="w-64 border-r border-[#1A202C] bg-[#0A0E18] p-4 flex flex-col justify-between">
                    <div className="space-y-6">
                        <div>
                            <h2 className="px-2 text-xs font-semibold uppercase tracking-wider text-[#4A5568]">Scientific Modules</h2>
                            <nav className="mt-2 space-y-1">
                                {[
                                    { id: "notebook", label: "Research Notebook", icon: BookOpen },
                                    { id: "datasets", label: "Dataset Registry", icon: Database },
                                    { id: "features", label: "Feature Pipeline Store", icon: Cpu },
                                    { id: "experiments", label: "Experiment Snapshot Logs", icon: Activity },
                                    { id: "collaboration", label: "Reviews & approvals", icon: Users },
                                    { id: "publishing", label: "PDF Report Publisher", icon: Printer }
                                ].map(tab => {
                                    const Icon = tab.icon;
                                    const isActive = activeTab === tab.id;
                                    return (
                                        <button
                                            key={tab.id}
                                            onClick={() => setActiveTab(tab.id)}
                                            className={`flex w-full items-center space-x-3 rounded-lg px-3 py-2 text-sm font-medium transition-colors ${isActive
                                                ? "bg-[#1E293B] text-white shadow-sm border border-[#2D3748]"
                                                : "text-[#94A3B8] hover:bg-[#111827] hover:text-[#E4E6EB]"
                                                }`}
                                        >
                                            <Icon className={`h-4 w-4 ${isActive ? "text-[#4F46E5]" : "text-[#4A5568]"}`} />
                                            <span>{tab.label}</span>
                                        </button>
                                    );
                                })}
                            </nav>
                        </div>

                        {/* General Project Metadata */}
                        <div className="rounded-lg bg-[#0E1325] border border-[#1E293B] p-3 text-xs space-y-2">
                            <span className="font-semibold text-white">Project Details</span>
                            <p className="text-[#94A3B8]">{selectedWorkspace.description}</p>
                            <div className="flex items-center space-x-2 pt-2 border-t border-[#1E293B]">
                                <span className="text-[#4F46E5] font-semibold">Scope: </span>
                                <span className="text-white">{selectedWorkspace.workspace_type}</span>
                            </div>
                        </div>
                    </div>

                    <div className="pt-4 border-t border-[#1E293B] text-[10px] text-[#4A5568] flex items-center justify-between">
                        <span>Kernel status: RUNNING</span>
                        <span className="h-2 w-2 rounded-full bg-green-500 animate-ping"></span>
                    </div>
                </aside>

                {/* Tab View Container */}
                <main className="flex-1 overflow-y-auto p-8">

                    {/* TAB 1: RESEARCH NOTEBOOK */}
                    {activeTab === "notebook" && (
                        <div className="space-y-6">
                            <div className="flex items-center justify-between">
                                <div>
                                    <h3 className="text-xl font-bold text-white">Interactive Research Workspace</h3>
                                    <p className="text-sm text-[#94A3B8]">Jupyter-ready interactive environment for sandbox design and quick signal testing.</p>
                                </div>
                                <button
                                    onClick={() => setCells([...cells, { id: generateRandomId(), type: "code", content: "# Write your quant logic here\n" }])}
                                    className="theme-btn-primary flex items-center space-x-2 rounded bg-[#4F46E5] hover:bg-[#4338CA] px-4 py-2 text-sm text-white font-medium"
                                >
                                    <Plus className="h-4 w-4" />
                                    <span>Insert Cell</span>
                                </button>
                            </div>

                            {/* Cells list */}
                            <div className="space-y-4">
                                {cells.map((cell, idx) => (
                                    <div key={cell.id} className="rounded-lg border border-[#1A202C] bg-[#0E1320] overflow-hidden shadow-md">
                                        {/* Header */}
                                        <div className="flex items-center justify-between bg-[#0A0D15] px-4 py-2 text-xs text-[#94A3B8] border-b border-[#1A202C]">
                                            <div className="flex items-center space-x-2">
                                                <span className="font-semibold text-white">[{idx + 1}]</span>
                                                <span className="uppercase text-[10px] tracking-wider bg-[#1B2535] px-1.5 py-0.5 rounded">{cell.type}</span>
                                            </div>

                                            {cell.type === "code" && (
                                                <button
                                                    onClick={() => runCell(cell.id, cell.content)}
                                                    disabled={cell.status === "running"}
                                                    className="flex items-center space-x-1 text-green-400 hover:text-green-300 font-semibold"
                                                >
                                                    {cell.status === "running" ? (
                                                        <span className="h-3 w-3 border-2 border-green-400 border-t-transparent rounded-full animate-spin"></span>
                                                    ) : (
                                                        <Play className="h-3.5 w-3.5" />
                                                    )}
                                                    <span>Run</span>
                                                </button>
                                            )}
                                        </div>

                                        {/* Content area */}
                                        <div className="p-3 font-mono text-sm">
                                            {cell.type === "code" ? (
                                                <textarea
                                                    value={cell.content}
                                                    onChange={(e) => {
                                                        const newContent = e.target.value;
                                                        setCells(prev => prev.map(c => c.id === cell.id ? { ...c, content: newContent } : c));
                                                    }}
                                                    rows={4}
                                                    className="w-full bg-transparent text-[#22C55E] placeholder-gray-600 focus:outline-none resize-none font-mono"
                                                />
                                            ) : (
                                                <div className="text-[#E2E8F0] font-sans prose prose-invert">
                                                    {cell.content}
                                                </div>
                                            )}
                                        </div>

                                        {/* Output area */}
                                        {cell.output && (
                                            <div className="bg-[#05070A] border-t border-[#1A202C] p-4 text-xs font-mono text-[#E2E8F0]">
                                                <span className="block text-[#4A5568] uppercase text-[10px] tracking-widest font-semibold mb-2">Output</span>
                                                <pre className="whitespace-pre-wrap">{cell.output}</pre>
                                            </div>
                                        )}
                                    </div>
                                ))}
                            </div>
                        </div>
                    )}

                    {/* TAB 2: DATASET REGISTRY */}
                    {activeTab === "datasets" && (
                        <div className="space-y-6">
                            <div>
                                <h3 className="text-xl font-bold text-white">Dataset Ingestion Registry</h3>
                                <p className="text-sm text-[#94A3B8]">Immutable repository for managing raw market data feeds, tick files, and alternative sentiment APIs.</p>
                            </div>

                            <div className="grid grid-cols-3 gap-6">
                                {/* List */}
                                <div className="col-span-1 space-y-3">
                                    <h4 className="text-sm font-semibold uppercase tracking-wider text-[#4A5568]">Feeds</h4>
                                    {datasets.map(d => (
                                        <div
                                            key={d.id}
                                            onClick={() => setSelectedDataset(d)}
                                            className={`cursor-pointer rounded-lg border p-4 transition-all ${selectedDataset.id === d.id
                                                ? "bg-[#1E293B] border-[#4F46E5] text-white"
                                                : "bg-[#0E1320] border-[#1A202C] hover:border-[#2D3748]"
                                                }`}
                                        >
                                            <span className="block font-bold text-sm">{d.name}</span>
                                            <span className="block text-xs text-[#94A3B8] mt-1">Source: {d.import_source}</span>
                                            <span className="inline-block text-[10px] bg-[#0A0E18] text-[#38BDF8] px-2 py-0.5 rounded mt-2 font-mono">v{d.current_version_str}</span>
                                        </div>
                                    ))}
                                </div>

                                {/* Spec Details */}
                                <div className="col-span-2 rounded-lg border border-[#1A202C] bg-[#0E1320] p-6 space-y-4">
                                    <div className="flex items-center justify-between border-b border-[#1A202C] pb-4">
                                        <div>
                                            <h4 className="text-lg font-bold text-white">{selectedDataset.name}</h4>
                                            <p className="text-sm text-[#94A3B8]">{selectedDataset.description}</p>
                                        </div>
                                        <span className="rounded bg-[#1A2F3B] text-[#38BDF8] border border-[#234A5F] px-3 py-1 font-mono text-xs">Type: {selectedDataset.data_type}</span>
                                    </div>

                                    {/* Schema fields */}
                                    <div>
                                        <span className="block text-xs font-semibold uppercase tracking-wider text-[#4A5568] mb-2">Column Schemas</span>
                                        <div className="overflow-hidden rounded border border-[#1F2733] bg-[#0A0D15]">
                                            <table className="min-w-full text-xs">
                                                <thead>
                                                    <tr className="border-b border-[#1F2733] bg-[#111622] text-[#94A3B8]">
                                                        <th className="px-4 py-2 text-left">Column Name</th>
                                                        <th className="px-4 py-2 text-left">Data Type</th>
                                                        <th className="px-4 py-2 text-left">Constraint</th>
                                                    </tr>
                                                </thead>
                                                <tbody>
                                                    {Object.entries(selectedDataset.schema_definition).map(([key, val]) => (
                                                        <tr key={key} className="border-b border-[#1F2733]">
                                                            <td className="px-4 py-2 font-mono text-white font-semibold">{key}</td>
                                                            <td className="px-4 py-2 font-mono text-[#38BDF8]">{val}</td>
                                                            <td className="px-4 py-2 text-[#94A3B8]">{key === "timestamp" ? "PRIMARY KEY" : "VALIDATED"}</td>
                                                        </tr>
                                                    ))}
                                                </tbody>
                                            </table>
                                        </div>
                                    </div>

                                    <div className="flex items-center space-x-4 pt-4 border-t border-[#1A202C]">
                                        <button className="flex items-center space-x-2 text-xs font-bold text-white bg-[#1E293B] border border-[#2D3748] rounded-lg px-4 py-2 hover:bg-[#2A374E] transition-all">
                                            <Download className="h-3.5 w-3.5 text-[#38BDF8]" />
                                            <span>Download Version Snapshot</span>
                                        </button>
                                        <button className="flex items-center space-x-2 text-xs font-bold text-white bg-[#0A0D15] border border-[#1A202C] rounded-lg px-4 py-2 hover:bg-[#111625] transition-all">
                                            <GitFork className="h-3.5 w-3.5 text-[#94A3B8]" />
                                            <span>Trace Parent Lineage</span>
                                        </button>
                                    </div>
                                </div>
                            </div>
                        </div>
                    )}

                    {/* TAB 3: FEATURE ENGINE */}
                    {activeTab === "features" && (
                        <div className="space-y-6">
                            <div>
                                <h3 className="text-xl font-bold text-white">Feature Store Pipelines</h3>
                                <p className="text-sm text-[#94A3B8]">Engineers robust indicators, lagging values, rolling windows, and alternative dataset features.</p>
                            </div>

                            <div className="grid grid-cols-3 gap-6">
                                {/* Inputs Setup Panel */}
                                <div className="col-span-1 border border-[#1A202C] bg-[#0E1320] rounded-lg p-6 space-y-6">
                                    <h4 className="text-sm font-semibold uppercase tracking-wider text-[#4A5568] border-b border-[#1E293B] pb-2">Target Dimensions</h4>

                                    {/* Slider fields */}
                                    <div className="space-y-4">
                                        <div>
                                            <div className="flex items-center justify-between text-xs font-medium mb-1">
                                                <span>Lag Periods</span>
                                                <span className="text-[#38BDF8] bold font-mono">{lagPeriod} lags</span>
                                            </div>
                                            <input
                                                type="range" min={1} max={5}
                                                value={lagPeriod}
                                                onChange={(e) => setLagPeriod(parseInt(e.target.value))}
                                                className="w-full accent-[#4F46E5] bg-[#111827] h-1 rounded-lg cursor-pointer"
                                            />
                                        </div>

                                        <div>
                                            <div className="flex items-center justify-between text-xs font-medium mb-1">
                                                <span>SMA Window Size</span>
                                                <span className="text-[#38BDF8] bold font-mono">{smaPeriod} days</span>
                                            </div>
                                            <input
                                                type="range" min={5} max={50}
                                                value={smaPeriod}
                                                onChange={(e) => setSmaPeriod(parseInt(e.target.value))}
                                                className="w-full accent-[#4F46E5] bg-[#111827] h-1 rounded-lg cursor-pointer"
                                            />
                                        </div>

                                        <div>
                                            <div className="flex items-center justify-between text-xs font-medium mb-1">
                                                <span>RSI Standard Window</span>
                                                <span className="text-[#38BDF8] bold font-mono">{rsiPeriod} days</span>
                                            </div>
                                            <input
                                                type="range" min={7} max={28}
                                                value={rsiPeriod}
                                                onChange={(e) => setRsiPeriod(parseInt(e.target.value))}
                                                className="w-full accent-[#4F46E5] bg-[#111827] h-1 rounded-lg cursor-pointer"
                                            />
                                        </div>
                                    </div>

                                    <button
                                        onClick={handleTransform}
                                        disabled={isTransforming}
                                        className="w-full theme-btn-primary flex items-center justify-center space-x-2 rounded bg-[#4F46E5] hover:bg-[#4338CA] px-4 py-2.5 text-sm text-white font-medium shadow"
                                    >
                                        {isTransforming ? (
                                            <>
                                                <span className="h-4 w-4 border-2 border-white border-t-transparent rounded-full animate-spin"></span>
                                                <span>Computing Features...</span>
                                            </>
                                        ) : (
                                            <>
                                                <Cpu className="h-4 w-4 text-white" />
                                                <span>Run Engineering Pipeline</span>
                                            </>
                                        )}
                                    </button>
                                </div>

                                {/* Transformed outputs display table */}
                                <div className="col-span-2 border border-[#1A202C] bg-[#0E1320] rounded-lg p-6 space-y-4">
                                    <h4 className="text-sm font-semibold uppercase tracking-wider text-[#4A5568] border-b border-[#1E293B] pb-2">Pipeline Output Snapshot</h4>

                                    {transformedData.length === 0 ? (
                                        <div className="flex flex-col items-center justify-center py-20 text-center space-y-3">
                                            <Terminal className="h-10 w-10 text-[#4A5568]" />
                                            <span className="text-[#94A3B8] text-sm">Please execute the pipeline on the left panel to engineer dataset columns.</span>
                                        </div>
                                    ) : (
                                        <div className="overflow-x-auto rounded border border-[#1F2733] bg-[#0A0D15]">
                                            <table className="min-w-full text-xs text-left">
                                                <thead>
                                                    <tr className="border-b border-[#1F2733] bg-[#111622] text-[#94A3B8]">
                                                        <th className="px-3 py-2">Timestamp</th>
                                                        <th className="px-3 py-2 text-right">Close</th>
                                                        <th className="px-3 py-2 text-right">Close_lag_1</th>
                                                        <th className="px-3 py-2 text-right">SMA({smaPeriod})</th>
                                                        <th className="px-3 py-2 text-right">RSI({rsiPeriod})</th>
                                                    </tr>
                                                </thead>
                                                <tbody>
                                                    {transformedData.map((row, idx) => (
                                                        <tr key={idx} className="border-b border-[#1E2532]">
                                                            <td className="px-3 py-2 font-mono text-[#94A3B8]">{row.timestamp}</td>
                                                            <td className="px-3 py-2 text-right font-medium text-white">${row.close.toFixed(1)}</td>
                                                            <td className="px-3 py-2 text-right font-mono text-yellow-500 font-semibold">{row.close_lag_1 ? `$${row.close_lag_1.toFixed(1)}` : "NaN"}</td>
                                                            <td className="px-3 py-2 text-right font-mono text-blue-400">{row.sma ? row.sma.toFixed(1) : "NaN"}</td>
                                                            <td className="px-3 py-2 text-right font-mono text-[#38BDF8]">{row.rsi ? row.rsi.toFixed(1) : "NaN"}</td>
                                                        </tr>
                                                    ))}
                                                </tbody>
                                            </table>
                                        </div>
                                    )}
                                </div>
                            </div>
                        </div>
                    )}

                    {/* TAB 4: EXPERIMENTS EXPLORER */}
                    {activeTab === "experiments" && (
                        <div className="space-y-6">
                            <div>
                                <h3 className="text-xl font-bold text-white">Experiment Snapshots & Trackers</h3>
                                <p className="text-sm text-[#94A3B8]">Immutable repository mapping dataset versions, features parameters, and backtesting metrics.</p>
                            </div>

                            {/* Snapshot comparison matrices */}
                            <div className="grid grid-cols-3 gap-6">

                                {/* Lists */}
                                <div className="col-span-1 space-y-3">
                                    <span className="block text-xs font-semibold uppercase tracking-wider text-[#4A5568]">Completed Snapshots</span>
                                    <div className="space-y-2">
                                        {snapshots.map(s => {
                                            const isSelected = selectedSnapshots.includes(s.id);
                                            return (
                                                <div
                                                    key={s.id}
                                                    onClick={() => toggleSnapshotSelection(s.id)}
                                                    className={`cursor-pointer rounded-lg border p-4 items-center flex justify-between transition-all ${isSelected
                                                        ? "bg-[#1E293B] border-[#4F46E5]"
                                                        : "bg-[#0E1320] border-[#1A202C] hover:border-[#2D3748]"
                                                        }`}
                                                >
                                                    <div>
                                                        <span className="block font-bold text-sm">{s.model_version}</span>
                                                        <span className="block text-xs text-[#94A3B8] font-mono mt-1">Sharpe: {s.sharpe_ratio.toFixed(2)}</span>
                                                    </div>
                                                    <div className="flex h-5 w-5 items-center justify-center rounded border border-[#2D3748] bg-[#0A0D15]">
                                                        {isSelected && <Check className="h-3 w-3 text-green-400" />}
                                                    </div>
                                                </div>
                                            );
                                        })}
                                    </div>
                                </div>

                                {/* Comparison Matrix Dashboard */}
                                <div className="col-span-2 border border-[#1A202C] bg-[#0E1320] rounded-lg p-6 space-y-6">
                                    <h4 className="text-sm font-semibold uppercase tracking-wider text-[#4A5568] border-b border-[#1E293B] pb-2">Model Comparison Engine</h4>

                                    {selectedSnapshots.length === 0 ? (
                                        <div className="flex flex-col items-center justify-center py-20 text-[#94A3B8] text-sm">
                                            <AlertTriangle className="h-8 w-8 text-[#4A5568] mb-2" />
                                            <span>Select snapshots from the left panel to compare accuracy metrics and trading quotients.</span>
                                        </div>
                                    ) : (
                                        <div className="space-y-6">
                                            <div className="overflow-x-auto rounded border border-[#1F2733] bg-[#0A0D15]">
                                                <table className="min-w-full text-xs text-left">
                                                    <thead>
                                                        <tr className="border-b border-[#1F2733] bg-[#111622] text-[#94A3B8]">
                                                            <th className="px-3 py-2">Model Version</th>
                                                            <th className="px-3 py-2 text-right">F1 Score</th>
                                                            <th className="px-3 py-2 text-right">Sharpe Ratio</th>
                                                            <th className="px-3 py-2 text-right">Sortino Ratio</th>
                                                            <th className="px-3 py-2 text-right">Max Drawdown</th>
                                                            <th className="px-3 py-2 text-right">Speed (ms)</th>
                                                        </tr>
                                                    </thead>
                                                    <tbody>
                                                        {snapshots
                                                            .filter(s => selectedSnapshots.includes(s.id))
                                                            .map(s => (
                                                                <tr key={s.id} className="border-b border-[#1E2532] text-white">
                                                                    <td className="px-3 py-2 font-bold">{s.model_version}</td>
                                                                    <td className="px-3 py-2 text-right font-mono text-[#38BDF8] font-bold">{(s.f1_score * 100).toFixed(1)}%</td>
                                                                    <td className="px-3 py-2 text-right font-mono text-green-400 font-bold">{s.sharpe_ratio.toFixed(2)}x</td>
                                                                    <td className="px-3 py-2 text-right font-mono text-purple-400">{s.sortino_ratio.toFixed(2)}x</td>
                                                                    <td className="px-3 py-2 text-right font-mono text-red-400">{(s.max_drawdown * 100).toFixed(1)}%</td>
                                                                    <td className="px-3 py-2 text-right font-mono text-gray-400">{s.latency_ms} ms</td>
                                                                </tr>
                                                            ))}
                                                    </tbody>
                                                </table>
                                            </div>

                                            {/* Micro-metrics explanation cards */}
                                            <div className="grid grid-cols-2 gap-4">
                                                <div className="rounded-lg bg-[#0A0D15] p-4 space-y-2 border border-[#1E2532]">
                                                    <div className="flex items-center space-x-2 text-green-400">
                                                        <TrendingUp className="h-4 w-4" />
                                                        <span className="text-xs font-bold uppercase tracking-wider">Top Sharpe Ratio Yield</span>
                                                    </div>
                                                    <span className="block text-lg font-bold text-white">
                                                        {snapshots
                                                            .filter(s => selectedSnapshots.includes(s.id))
                                                            .sort((a, b) => b.sharpe_ratio - a.sharpe_ratio)[0]?.model_version || "None"}
                                                    </span>
                                                    <p className="text-xs text-[#94A3B8]">Yielding maximum risk-adjusted strategy return during backtest trials.</p>
                                                </div>

                                                <div className="rounded-lg bg-[#0A0D15] p-4 space-y-2 border border-[#1E2532]">
                                                    <div className="flex items-center space-x-2 text-[#38BDF8]">
                                                        <Layers className="h-4 w-4" />
                                                        <span className="text-xs font-bold uppercase tracking-wider">Top Classification F1</span>
                                                    </div>
                                                    <span className="block text-lg font-bold text-white">
                                                        {snapshots
                                                            .filter(s => selectedSnapshots.includes(s.id))
                                                            .sort((a, b) => b.f1_score - a.f1_score)[0]?.model_version || "None"}
                                                    </span>
                                                    <p className="text-xs text-[#94A3B8]">Demonstrating maximum validation recall-precision balance parameters.</p>
                                                </div>
                                            </div>
                                        </div>
                                    )}
                                </div>
                            </div>
                        </div>
                    )}

                    {/* TAB 5: COLLABORATION REVIEWS */}
                    {activeTab === "collaboration" && (
                        <div className="space-y-6">
                            <div>
                                <h3 className="text-xl font-bold text-white">Peer Research Reviews</h3>
                                <p className="text-sm text-[#94A3B8]">Review board for co-author approvals, risk assessments, and model deployment gates.</p>
                            </div>

                            <div className="grid grid-cols-3 gap-6">

                                {/* Timeline */}
                                <div className="col-span-2 border border-[#1A202C] bg-[#0E1320] rounded-lg p-6 space-y-6">
                                    <h4 className="text-sm font-semibold uppercase tracking-wider text-[#4A5568] border-b border-[#1E293B] pb-2">Active Review Thread</h4>

                                    <div className="space-y-4">
                                        {reviews.map((r, idx) => (
                                            <div key={idx} className="rounded-lg bg-[#0A0D15] border border-[#1E2532] p-4 space-y-2">
                                                <div className="flex items-center justify-between text-xs pb-1 border-b border-[#1E2532]">
                                                    <span className="font-bold text-white">{r.author}</span>
                                                    <div className="flex items-center space-x-2">
                                                        <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${r.status === "APPROVED"
                                                            ? "bg-green-950 text-green-400"
                                                            : "bg-[#2D2A18] text-yellow-500"
                                                            }`}>{r.status}</span>
                                                        <span className="text-[#4A5568] font-mono">{r.date}</span>
                                                    </div>
                                                </div>
                                                <p className="text-sm text-[#E2E8F0] italic">"{r.comment}"</p>
                                            </div>
                                        ))}
                                    </div>

                                    {/* Comment Ingestion box */}
                                    <div className="space-y-3">
                                        <span className="block text-xs font-semibold uppercase tracking-wider text-[#4A5568]">Append Log Comment</span>
                                        <textarea
                                            value={newComment}
                                            onChange={(e) => setNewComment(e.target.value)}
                                            placeholder="Comment on max drawdowns or historical parameter choices..."
                                            rows={3}
                                            className="w-full rounded border border-[#1A202C] bg-[#05070A] p-3 text-sm text-white placeholder-gray-600 focus:outline-none focus:ring-1 focus:ring-[#4F46E5] resize-none"
                                        />
                                        <div className="flex items-center justify-end space-x-2">
                                            <button
                                                onClick={() => {
                                                    if (newComment.trim()) {
                                                        setReviews([...reviews, { id: generateRandomId(), author: "Self (Researcher)", status: "APPROVED", comment: newComment, date: "2026-07-22" }]);
                                                        setNewComment("");
                                                    }
                                                }}
                                                className="rounded bg-[#1E293B] hover:bg-[#2C384E] text-[#38BDF8] border border-[#4F46E5] px-4 py-1.5 text-xs text-white"
                                            >
                                                Publish Approval
                                            </button>
                                        </div>
                                    </div>
                                </div>

                                {/* Team Status Summary */}
                                <div className="col-span-1 border border-[#1A202C] bg-[#0E1320] rounded-lg p-6 space-y-6">
                                    <h4 className="text-sm font-semibold uppercase tracking-wider text-[#4A5568] border-b border-[#1E293B] pb-2">Status Audit</h4>
                                    <div className="space-y-4">
                                        <div className="flex items-center justify-between text-xs">
                                            <span className="text-[#94A3B8]">Review Status</span>
                                            <span className="rounded bg-green-950 border border-green-700 px-2 py-0.5 text-green-400 font-bold">APPROVED (2/2)</span>
                                        </div>

                                        <div className="flex items-center justify-between text-xs">
                                            <span className="text-[#94A3B8]">Publication State</span>
                                            <span className="text-yellow-500 font-bold">DRAFT</span>
                                        </div>

                                        <div className="flex items-center justify-between text-xs pt-4 border-t border-[#1E293B]">
                                            <span className="text-[#94A3B8]">Coauthors</span>
                                            <span className="text-white font-medium">3 Researchers</span>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        </div>
                    )}

                    {/* TAB 6: PUBLISHING CENTER */}
                    {activeTab === "publishing" && (
                        <div className="space-y-6">
                            <div>
                                <h3 className="text-xl font-bold text-white">Institutional PDF Report Publisher</h3>
                                <p className="text-sm text-[#94A3B8]">Generates professional research papers, backtesting reports, and models cards suitable for audit review.</p>
                            </div>

                            <div className="grid grid-cols-3 gap-6">
                                {/* Generation settings */}
                                <div className="col-span-1 border border-[#1A202C] bg-[#0E1320] rounded-lg p-6 space-y-4">
                                    <h4 className="text-sm font-semibold uppercase tracking-wider text-[#4A5568] border-b border-[#1E293B] pb-2">Render Settings</h4>

                                    <div className="space-y-3">
                                        <div>
                                            <label className="block text-xs text-[#94A3B8] mb-1 font-semibold">Report Title (PDF Header)</label>
                                            <input
                                                type="text"
                                                value={reportTitle}
                                                onChange={(e) => setReportTitle(e.target.value)}
                                                className="w-full rounded border border-[#1A202C] bg-[#0A0D15] px-3 py-1.5 text-xs text-white focus:outline-none focus:ring-1 focus:ring-[#4F46E5]"
                                            />
                                        </div>

                                        <div>
                                            <label className="block text-xs text-[#94A3B8] mb-1 font-semibold">Report Layout Template</label>
                                            <select className="w-full rounded border border-[#1A202C] bg-[#0A0D15] px-3 py-1.5 text-xs text-white focus:outline-none">
                                                <option>AlphaForge Institutional PDF</option>
                                                <option>AIMS Backtesting Metrics Sheet</option>
                                                <option>Securities Exchange Audit Standard</option>
                                            </select>
                                        </div>
                                    </div>

                                    <button
                                        onClick={handlePublish}
                                        disabled={isGeneratingReport}
                                        className="w-full theme-btn-primary flex items-center justify-center space-x-2 rounded bg-[#4F46E5] hover:bg-[#4338CA] px-4 py-2 text-sm text-white font-medium"
                                    >
                                        {isGeneratingReport ? (
                                            <>
                                                <span className="h-4 w-4 border-2 border-white border-t-transparent rounded-full animate-spin"></span>
                                                <span>Compiling LaTeX PDF...</span>
                                            </>
                                        ) : (
                                            <>
                                                <Printer className="h-4 w-4 text-white" />
                                                <span>Publish Institutional Report</span>
                                            </>
                                        )}
                                    </button>
                                </div>

                                {/* Report logs/preview */}
                                <div className="col-span-2 border border-[#1A202C] bg-[#0E1320] rounded-lg p-6 space-y-4">
                                    <h4 className="text-sm font-semibold uppercase tracking-wider text-[#4A5568] border-b border-[#1E293B] pb-2">Generated Publications Catalog</h4>

                                    {reportDownloadPath ? (
                                        <div className="rounded-lg bg-[#0A0D15] border border-[#1E2532] p-6 text-center space-y-4">
                                            <div className="flex items-center justify-center space-x-2 text-green-400">
                                                <Check className="h-5 w-5" />
                                                <span className="font-bold text-sm">Report Compiled Successfully!</span>
                                            </div>

                                            <div className="text-xs space-y-1">
                                                <p className="font-bold text-white">{reportTitle}</p>
                                                <p className="text-[#94A3B8]">Target: {reportDownloadPath}</p>
                                            </div>

                                            <div className="flex items-center justify-center pt-2">
                                                <a
                                                    href={reportDownloadPath}
                                                    download
                                                    className="flex items-center space-x-2 rounded bg-[#10B981] hover:bg-[#059669] px-6 py-2 text-xs text-white font-bold transition-all shadow"
                                                >
                                                    <Download className="h-4 w-4" />
                                                    <span>Download Institutional PDF</span>
                                                </a>
                                            </div>
                                        </div>
                                    ) : (
                                        <div className="py-20 flex flex-col items-center justify-center text-center space-y-3">
                                            <Printer className="h-10 w-10 text-[#4A5568]" />
                                            <span className="text-[#94A3B8] text-sm">Initiate PDF generation to build printable report snapshots.</span>
                                        </div>
                                    )}
                                </div>
                            </div>
                        </div>
                    )}
                </main>
            </div>
        </div>
    );
}
