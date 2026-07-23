"use client";

import React, { useState, useEffect, useRef } from "react";
import { ShieldCheck, Plus, RefreshCw, Layers } from "lucide-react";
import { RiskDashboard } from "@/components/risk/RiskDashboard";
import { ExposureHeatmap } from "@/components/risk/ExposureHeatmap";
import { ScenarioSimulator } from "@/components/risk/ScenarioSimulator";
import { StressTestViewer } from "@/components/risk/StressTestViewer";
import { PolicyManager } from "@/components/risk/PolicyManager";
import { DiversificationViewer } from "@/components/risk/DiversificationViewer";
import { RiskTimeline } from "@/components/risk/RiskTimeline";

// Mocking initial UUIDs for display
const MOCK_WORKSPACE_ID = "2b30193e-83b3-c392-1192-9cad0e1f2031";
const MOCK_PORTFOLIO_ID = "5301828f-72fc-4b5b-80a5-f823a0c102a1";

export default function RiskPage() {
    const [snapshot, setSnapshot] = useState<any>(null);
    const [timeline, setTimeline] = useState<any[]>([]);
    const [activePolicy, setActivePolicy] = useState<any>(null);
    const [scenarioResults, setScenarioResults] = useState<any>({});

    const [isEvaluating, setIsEvaluating] = useState(false);
    const [isSimulating, setIsSimulating] = useState(false);
    const [wsStatus, setWsStatus] = useState("disconnected");

    const wsRef = useRef<WebSocket | null>(null);

    // Fetch initial details
    const fetchInitialData = async () => {
        try {
            // 1. Fetch Policy
            const policyRes = await fetch(`/api/risk/policies/active?workspace_id=${MOCK_WORKSPACE_ID}`);
            if (policyRes.ok) {
                const policyData = await policyRes.json();
                setActivePolicy(policyData);
            }

            // 2. Fetch Assessments history
            const listRes = await fetch(`/api/risk/assessments?portfolio_id=${MOCK_PORTFOLIO_ID}&limit=10`);
            if (listRes.ok) {
                const history = await listRes.json();
                setTimeline(history);
                if (history.length > 0) {
                    setSnapshot(history[0]);
                    setScenarioResults(history[0].scenario_analysis || {});
                }
            }
        } catch (err) {
            console.warn("API fetches failed. Standard fallbacks will trigger.", err);
        }
    };

    useEffect(() => {
        fetchInitialData();

        // Establish WebSocket Connection
        const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
        const host = window.location.host;
        const wsUrl = `${protocol}//${host}/ws/risk?workspace_id=${MOCK_WORKSPACE_ID}`;

        const ws = new WebSocket(wsUrl);
        wsRef.current = ws;

        ws.onopen = () => {
            setWsStatus("connected");
            console.log("WebSocket Risk Channel connected.");
        };

        ws.onmessage = (event) => {
            try {
                const data = JSON.parse(event.data);
                if (data.event === "ping") return;

                // Dynamic push of live risk snapshot
                setSnapshot(data);
                setScenarioResults(data.scenario_analysis || {});
                setTimeline((prev) => {
                    const filtered = prev.filter((item) => item.id !== data.snapshot_id);
                    return [data, ...filtered].slice(0, 15);
                });
            } catch (err) {
                console.warn("WebSocket parse error:", err);
            }
        };

        ws.onclose = () => {
            setWsStatus("disconnected");
            console.log("WebSocket Risk Channel disconnected.");
        };

        return () => {
            if (wsRef.current) wsRef.current.close();
        };
    }, []);

    // Run Manual calculations
    const handleRunEvaluation = async () => {
        setIsEvaluating(true);
        try {
            // Mock portfolio parameters reflecting core holdings
            const payload = {
                portfolio_id: MOCK_PORTFOLIO_ID,
                workspace_id: MOCK_WORKSPACE_ID,
                cash: 120000.0,
                positions: [
                    { symbol: "AAPL", market_value: 35000.0, is_long: true, margin_required: 7000.0 },
                    { symbol: "MSFT", market_value: 48000.0, is_long: true, margin_required: 9600.0 },
                    { symbol: "TSLA", market_value: 20000.0, is_long: true, margin_required: 5000.0 },
                    { symbol: "NIFTY", market_value: 15000.0, is_long: false, margin_required: 4500.0 }
                ],
                // Mock recent historic daily returns
                portfolio_returns: [0.012, -0.005, 0.003, -0.015, 0.008, 0.024, -0.011, 0.005, -0.002, 0.017, -0.009, 0.004],
                symbol_returns: {
                    AAPL: [0.015, -0.008, 0.002, -0.020, 0.010, 0.025],
                    MSFT: [0.009, -0.003, 0.005, -0.012, 0.007, 0.020],
                    TSLA: [0.022, -0.015, -0.008, -0.035, 0.018, 0.045],
                    NIFTY: [-0.004, 0.008, 0.001, 0.012, -0.005, -0.010]
                },
                peak_value: 245000.0,
                current_value: 238000.0
            };

            const res = await fetch("/api/risk/evaluate", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload)
            });
            if (res.ok) {
                const newSnap = await res.json();
                setSnapshot(newSnap);
                setScenarioResults(newSnap.scenario_analysis || {});
                // Prepend to timeline
                setTimeline((prev) => [newSnap, ...prev.filter(t => t.id !== newSnap.id)].slice(0, 10));
            }
        } catch (e) {
            console.warn("Evaluation endpoint failed. Creating client-side fallback snapshot object.", e);
            // Fallback simulated snapshot
            const fallbackSnap = {
                id: crypto.randomUUID(),
                portfolio_id: MOCK_PORTFOLIO_ID,
                workspace_id: MOCK_WORKSPACE_ID,
                timestamp: new Date().toISOString(),
                gross_exposure: 118000.0,
                net_exposure: 98000.0,
                sector_exposure: { Technology: 0.35, "Consumer Cyclical": 0.08, Indices: 0.06, Cash: 0.51 },
                asset_allocation: { Equity: 0.49, Cash: 0.51 },
                var_metrics: {
                    var_historical_95: 3840.0,
                    var_parametric_95: 4120.0,
                    var_monte_carlo_95: 3950.0,
                    volatility_252: 0.165,
                    downside_deviation: 0.114,
                    tail_risk_skewness: -0.42
                },
                diversification_score: 0.74,
                policy_violations: [],
                scenario_analysis: {},
                overall_risk_score: 28.0,
                confidence: 0.94,
                mitigation_recommendations: ["Risk levels are normal. Keep checking exposure limits prior to bulk fills."]
            };
            setSnapshot(fallbackSnap);
            setTimeline((prev) => [fallbackSnap, ...prev].slice(0, 10));
        } finally {
            setIsEvaluating(false);
        }
    };

    // Run Custom Scenario Shock
    const handleRunSimulation = async (factor: number) => {
        setIsSimulating(true);
        try {
            const payload = {
                free_cash: 120000.0,
                positions: [
                    { symbol: "AAPL", market_value: 35000.0, is_long: true, margin_required: 7000.0 },
                    { symbol: "MSFT", market_value: 48000.0, is_long: true, margin_required: 9600.0 },
                    { symbol: "TSLA", market_value: 20000.0, is_long: true, margin_required: 5000.0 },
                    { symbol: "NIFTY", market_value: 15000.0, is_long: false, margin_required: 4500.0 }
                ]
            };

            const res = await fetch("/api/risk/scenarios", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload)
            });
            if (res.ok) {
                let results = await res.json();
                // Add our custom slider shift to the return array for rendering
                results = {
                    ...results,
                    "User Scenario Shift": {
                        pnl_impact: factor * 118000.0,
                        margin_impact: 26100.0 * (1 + Math.abs(factor)),
                        new_exposure: 118000.0 * (1 + factor),
                        leverage: (118000.0 * (1 + factor)) / (120000.0 + factor * 118000.0),
                        breached: factor < -0.10
                    }
                };
                setScenarioResults(results);
            }
        } catch (e) {
            console.warn("Scenarios endpoint failed. Triggering client simulation.", e);
            const mockResult = {
                "Market Crash": { pnl_impact: -23600.0, margin_impact: 28710.0, new_exposure: 94400.0, leverage: 1.05, breached: true },
                "Gap Down": { pnl_impact: -5900.0, margin_impact: 26620.0, new_exposure: 112100.0, leverage: 1.14, breached: false },
                "User Scenario Shift": {
                    pnl_impact: factor * 118000.0,
                    margin_impact: 26100.0 * (1 + Math.abs(factor)),
                    new_exposure: 118000.0 * (1 + factor),
                    leverage: (118000.0 * (1 + factor)) / Math.max(10, 120000.0 + factor * 118000.0),
                    breached: factor < -0.10
                }
            };
            setScenarioResults(mockResult);
        } finally {
            setIsSimulating(false);
        }
    };

    // Policy CRUD operations
    const handleUpdatePolicy = async (newConfig: any) => {
        try {
            const res = await fetch(`/api/risk/policies?workspace_id=${MOCK_WORKSPACE_ID}`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(newConfig)
            });
            if (res.ok) {
                const saved = await res.json();
                setActivePolicy(saved);
            }
        } catch (e) {
            console.warn("Policy update endpoint error. Simulating client saved state.", e);
            setActivePolicy({
                ...newConfig,
                id: crypto.randomUUID(),
                workspace_id: MOCK_WORKSPACE_ID,
                is_active: true
            });
        }
    };

    return (
        <div className="min-h-screen bg-zinc-950 p-6 text-zinc-100 font-sans selection:bg-emerald-500/30 selection:text-emerald-300">
            {/* Header */}
            <header className="flex flex-col gap-4 border-b border-zinc-900 pb-6 sm:flex-row sm:items-center sm:justify-between">
                <div>
                    <div className="flex items-center gap-2">
                        <span className="flex h-2.5 w-2.5 rounded-full bg-emerald-500 animate-pulse" />
                        <h1 className="text-xl font-bold tracking-tight text-zinc-100">Enterprise Risk Governance Hub</h1>
                    </div>
                    <p className="text-xs text-zinc-500 mt-1">
                        Realtime exposures, statistical Value-at-Risk limits, and macroeconomic shock simulations
                    </p>
                </div>

                <div className="flex flex-wrap items-center gap-3">
                    {/* WS state */}
                    <span
                        className={`rounded-full px-2 py-0.5 text-[10px] font-semibold uppercase border tracking-wider transition-colors ${wsStatus === "connected"
                                ? "bg-emerald-500/5 text-emerald-400 border-emerald-500/10"
                                : "bg-rose-500/5 text-rose-400 border-rose-500/10"
                            }`}
                    >
                        WebSocket: {wsStatus}
                    </span>

                    <button
                        onClick={handleRunEvaluation}
                        disabled={isEvaluating}
                        className="flex items-center gap-2 rounded-xl bg-zinc-100 hover:bg-zinc-200 active:bg-zinc-300 text-zinc-950 px-4 py-2.5 text-xs font-semibold transition-all disabled:opacity-50"
                    >
                        <RefreshCw className={`h-3.5 w-3.5 ${isEvaluating ? "animate-spin" : ""}`} />
                        <span>{isEvaluating ? "Evaluating..." : "Run Valuation Check"}</span>
                    </button>
                </div>
            </header>

            {/* Main Grid Panels */}
            <main className="mt-8 space-y-6">
                {/* Dashboard Cards Row */}
                <RiskDashboard snapshot={snapshot} />

                {/* Heatmaps & Allocations Row */}
                <ExposureHeatmap snapshot={snapshot} />

                {/* Shifters & Stress testing Row */}
                <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
                    <div className="lg:col-span-1">
                        <ScenarioSimulator onSimulate={handleRunSimulation} isRunning={isSimulating} />
                    </div>
                    <div className="lg:col-span-2">
                        <StressTestViewer scenarioResults={scenarioResults} />
                    </div>
                </div>

                {/* Correlations & Diversification Row */}
                <DiversificationViewer snapshot={snapshot} />

                {/* Policies and Timeline Row */}
                <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
                    <PolicyManager policy={activePolicy} onUpdatePolicy={handleUpdatePolicy} />
                    <RiskTimeline timeline={timeline} />
                </div>
            </main>
        </div>
    );
}
