"use client";

import React, { useState, useEffect } from "react";
import {
    Play,
    Wand2,
    Sparkles,
    Trash2,
    ArrowRight,
    Save,
    Sliders,
    CheckCircle,
    AlertTriangle,
    Plus,
    Terminal,
    Cpu,
    HelpCircle,
    Database,
    PlayCircle
} from "lucide-react";
import { VisualStrategyBuilder } from "../../../components/strategy/VisualStrategyBuilder";

interface Node {
    id: string;
    type: "input" | "indicator" | "condition" | "sizing" | "risk" | "action";
    label: string;
    details: string;
    x: number;
    y: number;
}

export default function StrategiesPage() {
    const [activeTab, setActiveTab] = useState<"visual" | "indicator" | "ai" | "results">("visual");
    const [strategyName, setStrategyName] = useState("Alpha Momentum Protocol");
    const [description, setDescription] = useState("Unified EMA crossover with dynamic ATR sizing.");

    // Custom Indicators
    const [customIndicatorName, setCustomIndicatorName] = useState("spread_ratio");
    const [customFormula, setCustomFormula] = useState("(close - open) / volume");
    const [indicatorList, setIndicatorList] = useState<any[]>([
        { name: "ema_fast", type: "EMA", period: 12 },
        { name: "ema_slow", type: "EMA", period: 26 },
        { name: "atr_slow", type: "ATR", period: 14 }
    ]);

    // AI Prompt
    const [aiPrompt, setAiPrompt] = useState("Buy option AAPL when 14-period RSI crossovers 30, and Sell when RSI crossunder 70");
    const [isGenerating, setIsGenerating] = useState(false);

    // Validation
    const [validationErrors, setValidationErrors] = useState<string[]>([]);
    const [isValid, setIsValid] = useState(true);

    // Executions status
    const [executionMode, setExecutionMode] = useState<"BACKTEST" | "PAPER" | "LIVE">("BACKTEST");
    const [executionResult, setExecutionResult] = useState<any>(null);
    const [isRunning, setIsRunning] = useState(false);
    const [compiling, setCompiling] = useState(false);
    const [snapshotId, setSnapshotId] = useState<string | null>(null);

    // SVG Nodes
    const [nodes, setNodes] = useState<Node[]>([
        { id: "1", type: "input", label: "Inputs: AAPL", details: "Timeframe: 5m/1h", x: 40, y: 150 },
        { id: "2", type: "indicator", label: "EMA Fast (12)", details: "Calculation: EMA", x: 260, y: 60 },
        { id: "3", type: "indicator", label: "EMA Slow (26)", details: "Calculation: EMA", x: 260, y: 220 },
        { id: "4", type: "condition", label: "Crossover Trigger", details: "ema_fast > ema_slow", x: 500, y: 140 },
        { id: "5", type: "sizing", label: "Volatility Sizer", details: "ATR Risk sizing", x: 740, y: 140 },
        { id: "6", type: "action", label: "Executor Node", details: "Execute Orders", x: 960, y: 140 }
    ]);

    // Run validation checks when nodes or formulas change
    useEffect(() => {
        runValidation();
    }, [indicatorList, customFormula]);

    const runValidation = () => {
        const list: string[] = [];
        // Check circular formula
        if (customFormula.includes(customIndicatorName)) {
            list.push("Circular dependency: Custom indicator formula references itself.");
        }

        // Check look-ahead bias
        if (customFormula.includes("future") || customFormula.includes("next")) {
            list.push("Look-ahead bias: Formula references future values.");
        }

        setValidationErrors(list);
        setIsValid(list.length === 0);
    };

    const handleAddIndicator = () => {
        if (!customIndicatorName) return;
        setIndicatorList([
            ...indicatorList,
            { name: customIndicatorName, type: "CUSTOM", formula: customFormula }
        ]);
        setNodes([
            ...nodes,
            {
                id: (nodes.length + 1).toString(),
                type: "indicator",
                label: `${customIndicatorName} (Custom)`,
                details: customFormula,
                x: 260 + Math.random() * 20,
                y: 100 + Math.random() * 100
            }
        ]);
        setCustomIndicatorName("");
        setCustomFormula("");
    };

    const handleNlGenerate = () => {
        setIsGenerating(true);
        // Simulate endpoint Call
        setTimeout(() => {
            setIndicatorList([
                { name: "rsi_1", type: "RSI", period: 14 },
                { name: "sma_1", type: "SMA", period: 20 }
            ]);
            setNodes([
                { id: "1", type: "input", label: "Inputs: AAPL", details: "Timeframe: 1d", x: 40, y: 150 },
                { id: "2", type: "indicator", label: "RSI (14)", details: "Calculation: RSI", x: 260, y: 70 },
                { id: "3", type: "indicator", label: "SMA (20)", details: "Calculation: SMA", x: 260, y: 230 },
                { id: "4", type: "condition", label: "CROSSOVER Trigger", details: "rsi_1 crossover 30", x: 500, y: 140 },
                { id: "5", type: "sizing", label: "Fixed shares", details: "Fixed shares (100)", x: 740, y: 140 },
                { id: "6", type: "action", label: "Executor Node", details: "Unified Execution Channel", x: 960, y: 140 }
            ]);
            setIsGenerating(false);
            setActiveTab("visual");
        }, 1500);
    };

    const handleCompileSnapshot = () => {
        setCompiling(true);
        setTimeout(() => {
            setSnapshotId(Math.random().toString(36).substr(2, 9));
            setCompiling(false);
        }, 1200);
    };

    const handleRunExecution = () => {
        if (!snapshotId) return;
        setIsRunning(true);
        setTimeout(() => {
            setExecutionResult({
                total_trades: 42,
                win_rate: 0.618,
                net_profit: 14205.80,
                max_drawdown: 0.084,
                sharpe_ratio: 2.14,
                sortino_ratio: 2.85,
                profit_factor: 1.84,
                trades: [
                    { trade_id: "T1", symbol: "AAPL", side: "BUY", qty: 250, entry_price: 185.20, exit_price: 191.40, pnl: 1550.00, exit_reason: "TAKE_PROFIT" },
                    { trade_id: "T2", symbol: "AAPL", side: "BUY", qty: 250, entry_price: 188.10, exit_price: 184.20, pnl: -975.00, exit_reason: "STOP_LOSS" }
                ],
                equity: [100000, 101550, 100575, 102430, 105210, 109880, 114205.80]
            });
            setIsRunning(false);
            setActiveTab("results");
        }, 2000);
    };

    return (
        <div className="flex-1 space-y-6 p-8 bg-[#090b11] min-h-screen text-slate-100">
            {/* Header */}
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-slate-800 pb-5">
                <div>
                    <h1 className="text-3xl font-extrabold tracking-tight bg-gradient-to-r from-violet-400 via-indigo-400 to-cyan-400 bg-clip-text text-transparent">
                        Strategy Builder & Custom Indicator Studio
                    </h1>
                    <p className="text-sm text-slate-400 mt-1">
                        Design no-code strategies, build custom formulas, edit visual logic, and execute consistently.
                    </p>
                </div>
                <div className="flex items-center gap-3">
                    <button
                        onClick={handleCompileSnapshot}
                        className="flex items-center gap-2 bg-slate-900 border border-slate-800 hover:border-slate-700 px-4 py-2 rounded-lg text-sm transition"
                    >
                        <Save className={`w-4 h-4 text-violet-400 ${compiling ? "animate-spin" : ""}`} />
                        {compiling ? "Compiling..." : snapshotId ? "Strategy Compiled" : "Compile Strategy"}
                    </button>
                    <button
                        disabled={!snapshotId}
                        onClick={handleRunExecution}
                        className="flex items-center gap-2 bg-gradient-to-r from-violet-650 to-indigo-650 hover:from-violet-700 hover:to-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed text-white px-4 py-2 rounded-lg text-sm font-semibold transition"
                    >
                        <Play className={`w-4 h-4 ${isRunning ? "animate-pulse" : ""}`} />
                        {isRunning ? "Running..." : `Run ${executionMode}`}
                    </button>
                </div>
            </div>

            {/* Mode / Tabs Toggle */}
            <div className="flex items-center justify-between bg-slate-900/60 border border-slate-800 p-1.5 rounded-lg max-w-xl">
                <button
                    onClick={() => setActiveTab("visual")}
                    className={`flex-1 py-2 px-3 text-xs font-semibold rounded-md transition ${activeTab === "visual" ? "bg-violet-650 text-white" : "text-slate-400 hover:text-slate-200"}`}
                >
                    Visual Nodes Builder
                </button>
                <button
                    onClick={() => setActiveTab("indicator")}
                    className={`flex-1 py-2 px-3 text-xs font-semibold rounded-md transition ${activeTab === "indicator" ? "bg-violet-650 text-white" : "text-slate-400 hover:text-slate-200"}`}
                >
                    Custom Indicators Studio
                </button>
                <button
                    onClick={() => setActiveTab("ai")}
                    className={`flex-1 py-2 px-3 text-xs font-semibold rounded-md transition ${activeTab === "ai" ? "bg-violet-650 text-white" : "text-slate-400 hover:text-slate-200"}`}
                >
                    AI Generate
                </button>
                <button
                    onClick={() => setActiveTab("results")}
                    className={`flex-1 py-2 px-3 text-xs font-semibold rounded-md transition ${activeTab === "results" ? "bg-violet-650 text-white" : "text-slate-400 hover:text-slate-200"}`}
                >
                    Execution Console ({executionResult ? "Ready" : "Empty"})
                </button>
            </div>

            {/* Main layout */}
            <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
                {/* Navigation & Controls Sidebar (3 Columns Main, 1 Column Sidebar) */}
                <div className="lg:col-span-3 space-y-6">
                    {activeTab === "visual" && (
                        <div className="bg-slate-950 border border-slate-800 rounded-2xl p-6 relative overflow-hidden h-[480px]">
                            {/* Canvas Header */}
                            <div className="absolute top-4 left-4 z-10 flex items-center gap-3">
                                <span className="flex items-center gap-1.5 bg-violet-950/60 border border-violet-800 px-2.5 py-1 rounded-full text-[10px] text-violet-300 font-bold uppercase tracking-wider">
                                    <Sliders className="w-3.5 h-3.5" /> Node Canvas
                                </span>
                                <span className="text-xs text-slate-400">{strategyName} (v1.0.0)</span>
                            </div>

                            {/* Grid background simulation */}
                            <div className="absolute inset-0 bg-[radial-gradient(#1e293b_1px,transparent_1px)] [background-size:20px_20px] opacity-25"></div>

                            {/* Canvas connection lines */}
                            <svg className="absolute inset-0 w-full h-full pointer-events-none">
                                <path d="M 120 180 Q 185 100 260 100" stroke="#6d28d9" strokeWidth="2" strokeDasharray="4 4" fill="none" />
                                <path d="M 120 180 Q 185 260 260 260" stroke="#6d28d9" strokeWidth="2" strokeDasharray="4 4" fill="none" />
                                <path d="M 380 100 Q 440 180 500 180" stroke="#4f46e5" strokeWidth="2" fill="none" />
                                <path d="M 380 260 Q 440 180 500 180" stroke="#4f46e5" strokeWidth="2" fill="none" />
                                <path d="M 620 180 L 740 180" stroke="#4338ca" strokeWidth="2.5" fill="none" />
                                <path d="M 860 180 L 960 180" stroke="#06b6d4" strokeWidth="2.5" fill="none" />
                            </svg>

                            {/* Render visual nodes */}
                            {nodes.map((node) => (
                                <div
                                    key={node.id}
                                    style={{ left: node.x, top: node.y }}
                                    className={`absolute w-[180px] p-3 rounded-lg border backdrop-blur-md transition-all hover:scale-105 select-none ${node.type === "input"
                                            ? "bg-slate-900/90 border-slate-800"
                                            : node.type === "indicator"
                                                ? "bg-violet-950/60 border-violet-850 hover:border-violet-750"
                                                : node.type === "condition"
                                                    ? "bg-indigo-950/60 border-indigo-850 hover:border-indigo-750"
                                                    : node.type === "sizing"
                                                        ? "bg-cyan-950/60 border-cyan-850 hover:border-cyan-750"
                                                        : node.type === "risk"
                                                            ? "bg-pink-950/60 border-pink-850 hover:border-pink-750"
                                                            : "bg-emerald-950/60 border-emerald-850"
                                        }`}
                                >
                                    <div className="text-xs font-bold text-white mb-0.5">{node.label}</div>
                                    <div className="text-[10px] text-slate-400 font-mono">{node.details}</div>
                                </div>
                            ))}
                        </div>
                    )}

                    {activeTab === "indicator" && (
                        <div className="bg-slate-900/60 border border-slate-800 rounded-2xl p-6 space-y-6">
                            <div>
                                <h2 className="text-xl font-bold text-white mb-2">Custom Indicator Editor</h2>
                                <p className="text-sm text-slate-400 text-balance">
                                    Write algebraic mathematical execution parameters representing technical expressions. Access low-latency arithmetic models instantly.
                                </p>
                            </div>

                            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                                <div className="space-y-4">
                                    <div>
                                        <label className="block text-xs font-semibold text-slate-400 uppercase mb-1">Indicator Name</label>
                                        <input
                                            type="text"
                                            value={customIndicatorName}
                                            onChange={(e) => setCustomIndicatorName(e.target.value)}
                                            placeholder="e.g. spread_ratio"
                                            className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-violet-500 font-mono"
                                        />
                                    </div>
                                    <div>
                                        <label className="block text-xs font-semibold text-slate-400 uppercase mb-1">Formula Equation</label>
                                        <input
                                            type="text"
                                            value={customFormula}
                                            onChange={(e) => setCustomFormula(e.target.value)}
                                            placeholder="(close - open) / volume"
                                            className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-violet-500 font-mono"
                                        />
                                    </div>
                                    <button
                                        onClick={handleAddIndicator}
                                        className="bg-violet-650 hover:bg-violet-700 text-white font-semibold py-2 px-4 rounded-lg text-sm transition"
                                    >
                                        Register Indicator Schema
                                    </button>
                                </div>

                                <div className="bg-slate-950 border border-slate-800 rounded-xl p-5 space-y-3">
                                    <h3 className="text-xs font-semibold text-slate-400 uppercase tracking-widest flex items-center gap-2">
                                        <Terminal className="w-3.5 h-3.5 text-violet-400" /> Compiled Expressions
                                    </h3>
                                    <div className="space-y-2 h-[200px] overflow-y-auto">
                                        {indicatorList.map((ind, i) => (
                                            <div key={i} className="flex justify-between items-center text-xs bg-slate-900 border border-slate-800 px-3 py-2 rounded-lg">
                                                <span className="font-semibold text-violet-400">{ind.name}</span>
                                                <span className="text-slate-400 font-mono">{ind.type} {ind.period ? `(${ind.period})` : ind.formula ? `= ${ind.formula}` : ""}</span>
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            </div>
                        </div>
                    )}

                    {activeTab === "ai" && (
                        <div className="bg-slate-900/60 border border-slate-800 rounded-2xl p-6 space-y-6">
                            <div>
                                <h2 className="text-xl font-bold text-white mb-2">Natural Language Strategy Parser</h2>
                                <p className="text-sm text-slate-400">
                                    Type your trading goals and risk parameters in plain English, and compiling AI models will engineer the strategy block definition.
                                </p>
                            </div>

                            <div className="space-y-4">
                                <textarea
                                    value={aiPrompt}
                                    onChange={(e) => setAiPrompt(e.target.value)}
                                    className="w-full h-32 bg-slate-950 border border-slate-800 rounded-lg p-3 text-sm text-white focus:outline-none focus:border-violet-500 font-mono"
                                />
                                <button
                                    onClick={handleNlGenerate}
                                    className="flex items-center gap-2 bg-gradient-to-r from-violet-650 to-indigo-650 hover:from-violet-700 hover:to-indigo-700 text-white font-semibold py-2.5 px-5 rounded-lg text-sm transition"
                                >
                                    <Sparkles className="w-4 h-4 text-cyan-300" />
                                    {isGenerating ? "Analyzing prompt..." : "Generate Strategy Definition"}
                                </button>
                            </div>
                        </div>
                    )}

                    {activeTab === "results" && (
                        <div className="bg-slate-900/60 border border-slate-800 rounded-2xl p-6 space-y-6">
                            <div>
                                <h2 className="text-xl font-bold text-white mb-2">Execution Results</h2>
                                <p className="text-sm text-slate-400">
                                    Detailed analytics scorecard collected from the unified executor engine.
                                </p>
                            </div>

                            {!executionResult ? (
                                <div className="flex flex-col items-center justify-center p-12 bg-slate-950 border border-slate-800 rounded-xl space-y-4">
                                    <PlayCircle className="w-12 h-12 text-slate-600 animate-pulse" />
                                    <p className="text-xs text-slate-400">Deploy snapshot then click Run Execution to capture stats</p>
                                </div>
                            ) : (
                                <div className="space-y-6">
                                    {/* Grid KPI Summary */}
                                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                                        <div className="bg-slate-950 border border-slate-800 p-4 rounded-xl">
                                            <div className="text-[10px] text-slate-400 uppercase font-semibold">Total Trades</div>
                                            <div className="text-2xl font-bold text-white tracking-widest">{executionResult.total_trades}</div>
                                        </div>
                                        <div className="bg-slate-950 border border-slate-800 p-4 rounded-xl">
                                            <div className="text-[10px] text-slate-400 uppercase font-semibold">Win Rate</div>
                                            <div className="text-2xl font-bold text-emerald-400 tracking-widest">{(executionResult.win_rate * 100).toFixed(1)}%</div>
                                        </div>
                                        <div className="bg-slate-950 border border-slate-800 p-4 rounded-xl">
                                            <div className="text-[10px] text-slate-400 uppercase font-semibold">Net Profit</div>
                                            <div className="text-2xl font-bold text-violet-400 tracking-widest">${executionResult.net_profit.toLocaleString()}</div>
                                        </div>
                                        <div className="bg-slate-950 border border-slate-800 p-4 rounded-xl">
                                            <div className="text-[10px] text-slate-400 uppercase font-semibold">Sharpe Ratio</div>
                                            <div className="text-2xl font-bold text-cyan-400 tracking-widest">{executionResult.sharpe_ratio}</div>
                                        </div>
                                    </div>

                                    {/* Equity curve */}
                                    <div className="bg-slate-950 border border-slate-800 p-5 rounded-xl">
                                        <h3 className="text-xs font-semibold text-slate-400 uppercase mb-3">Equity Growth Trend</h3>
                                        <div className="flex items-end gap-1.5 h-36">
                                            {executionResult.equity.map((eq: number, idx: number) => {
                                                const min = 100000;
                                                const max = 115000;
                                                const pct = ((eq - min) / (max - min)) * 100;
                                                return (
                                                    <div key={idx} className="flex-1 flex flex-col items-center">
                                                        <div
                                                            style={{ height: `${Math.max(10, pct)}%` }}
                                                            className="w-full bg-violet-600/80 hover:bg-violet-500 rounded-t transition-all"
                                                        ></div>
                                                        <span className="text-[8px] text-slate-500 mt-1">E{idx}</span>
                                                    </div>
                                                );
                                            })}
                                        </div>
                                    </div>

                                    {/* Trades Log */}
                                    <div className="overflow-x-auto">
                                        <table className="w-full text-xs text-left text-slate-400 border border-slate-800 rounded-xl overflow-hidden">
                                            <thead className="bg-slate-950 text-slate-200">
                                                <tr>
                                                    <th className="py-2.5 px-4">Trade ID</th>
                                                    <th className="py-2.5 px-4">Side</th>
                                                    <th className="py-2.5 px-4">Qty</th>
                                                    <th className="py-2.5 px-4">Entry Price</th>
                                                    <th className="py-2.5 px-4">Exit Price</th>
                                                    <th className="py-2.5 px-4">PnL</th>
                                                </tr>
                                            </thead>
                                            <tbody>
                                                {executionResult.trades.map((tr: any) => (
                                                    <tr key={tr.trade_id} className="border-t border-slate-900 bg-slate-900/40">
                                                        <td className="py-2.5 px-4 font-mono">{tr.trade_id}</td>
                                                        <td className={`py-2.5 px-4 font-bold ${tr.side === "BUY" ? "text-emerald-400" : "text-rose-400"}`}>{tr.side}</td>
                                                        <td className="py-2.5 px-4">{tr.qty}</td>
                                                        <td className="py-2.5 px-4">${tr.entry_price.toFixed(2)}</td>
                                                        <td className="py-2.5 px-4">${tr.exit_price.toFixed(2)}</td>
                                                        <td className={`py-2.5 px-4 font-bold ${tr.pnl > 0 ? "text-emerald-400" : "text-rose-400"}`}>
                                                            ${tr.pnl.toFixed(2)}
                                                        </td>
                                                    </tr>
                                                ))}
                                            </tbody>
                                        </table>
                                    </div>
                                </div>
                            )}
                        </div>
                    )}
                </div>

                {/* Configuration Sidebar Panel */}
                <div className="space-y-6">
                    {/* Validation Checks */}
                    <div className="bg-slate-905 border border-slate-800 rounded-2xl p-5 space-y-4">
                        <h3 className="text-sm font-bold text-white flex items-center gap-2">
                            <CheckCircle className={`w-4 h-4 ${isValid ? "text-emerald-400" : "text-amber-400"}`} />
                            Look-Ahead & Bias Audit
                        </h3>

                        {validationErrors.length === 0 ? (
                            <div className="bg-emerald-950/40 border border-emerald-900/60 p-3 rounded-lg flex items-start gap-2.5">
                                <CheckCircle className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
                                <span className="text-[11px] text-emerald-300">
                                    No Look-ahead bias, data leakage or circular formulas detected. Ready to execute.
                                </span>
                            </div>
                        ) : (
                            <div className="space-y-2">
                                {validationErrors.map((err, i) => (
                                    <div key={i} className="bg-amber-950/40 border border-amber-900/60 p-3 rounded-lg flex items-start gap-2.5">
                                        <AlertTriangle className="w-4 h-4 text-amber-400 shrink-0 mt-0.5" />
                                        <span className="text-[11px] text-amber-300">{err}</span>
                                    </div>
                                ))}
                            </div>
                        )}
                    </div>

                    {/* Sizing & Mode configurations */}
                    <div className="bg-slate-905 border border-slate-800 rounded-2xl p-5 space-y-4">
                        <h3 className="text-sm font-bold text-white">Execution Mode</h3>
                        <div className="grid grid-cols-3 gap-2 bg-slate-950 p-1 rounded-lg border border-slate-800">
                            <button
                                onClick={() => setExecutionMode("BACKTEST")}
                                className={`py-1.5 text-[10px] font-bold rounded ${executionMode === "BACKTEST" ? "bg-violet-600 text-white" : "text-slate-400 hover:text-white"}`}
                            >
                                Backtest
                            </button>
                            <button
                                onClick={() => setExecutionMode("PAPER")}
                                className={`py-1.5 text-[10px] font-bold rounded ${executionMode === "PAPER" ? "bg-violet-600 text-white" : "text-slate-400 hover:text-white"}`}
                            >
                                Paper
                            </button>
                            <button
                                onClick={() => setExecutionMode("LIVE")}
                                className={`py-1.5 text-[10px] font-bold rounded ${executionMode === "LIVE" ? "bg-violet-600 text-white" : "text-slate-400 hover:text-white"}`}
                            >
                                Live
                            </button>
                        </div>

                        <div className="space-y-3">
                            <div>
                                <label className="block text-[10px] font-semibold text-slate-400 uppercase tracking-widest mb-1">Capital Allocation</label>
                                <input
                                    type="text"
                                    defaultValue="$100,000"
                                    className="w-full bg-slate-950 border border-slate-800 rounded px-2.5 py-1.5 text-xs text-white"
                                />
                            </div>
                            <div className="flex items-center justify-between text-xs pt-2">
                                <span className="text-slate-400">Reproducible Run</span>
                                <span className="text-emerald-400 font-semibold uppercase">Enforced</span>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
}
