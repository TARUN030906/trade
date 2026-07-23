'use client';

import React, { useState } from 'react';
import {
    Activity,
    Cpu,
    Layers,
    RefreshCw,
    ShieldAlert,
    Sliders,
    TrendingUp,
    Zap,
    CheckCircle2,
    AlertTriangle,
    Play,
    TrendingDown
} from 'lucide-react';

interface Twin {
    twin_id: string;
    name: string;
    twin_type: string;
    description: string;
    version: string;
    syncStatus: 'SYNCED' | 'OUT_OF_SYNC';
    lastSynced: string;
}

export default function DigitalTwinDashboard() {
    const [activeTab, setActiveTab] = useState<'twins' | 'montecarlo' | 'stress' | 'decisions'>('twins');

    // Custom mock database states for premium preview
    const [twins, setTwins] = useState<Twin[]>([
        { twin_id: 't-1', name: 'Global Equities Portfolio Twin', twin_type: 'PORTFOLIO', description: 'Replicates AAPL, MSFT, TSLA core assets', version: '1.0.4', syncStatus: 'SYNCED', lastSynced: 'Just Now' },
        { twin_id: 't-2', name: 'US Core Market Indexes Twin', twin_type: 'MARKET', description: 'Feeds S&P 500, Volatility (VIX) and Macro Yield spreads', version: '1.0.3', syncStatus: 'SYNCED', lastSynced: '2 mins ago' },
        { twin_id: 't-3', name: 'AI Quantitative Models Twin', twin_type: 'AI_MODEL', description: 'Tracks Sentiment and Predictions execution model state', version: '1.0.0', syncStatus: 'OUT_OF_SYNC', lastSynced: '1 hour ago' },
        { twin_id: 't-4', name: 'Trading Floor Execution Workflow Twin', twin_type: 'WORKFLOW', description: 'Simulates active routing throughput and backpressures', version: '1.0.1', syncStatus: 'SYNCED', lastSynced: 'Just Now' }
    ]);

    const [syncingId, setSyncingId] = useState<string | null>(null);

    // Monte Carlo parameters
    const [iterations, setIterations] = useState(100);
    const [days, setDays] = useState(30);
    const [drift, setDrift] = useState(0.05);
    const [volatility, setVolatility] = useState(0.20);
    const [mcResult, setMcResult] = useState<any | null>(null);
    const [simLoading, setSimLoading] = useState(false);

    // Stress tests
    const [selectedShock, setSelectedShock] = useState('CRASH_SCENARIOS');
    const [stressResult, setStressResult] = useState<any | null>(null);

    // Decision metrics
    const [optResult, setOptResult] = useState<any | null>(null);

    const handleSyncTwin = (id: string) => {
        setSyncingId(id);
        setTimeout(() => {
            setTwins(prev => prev.map(t => t.twin_id === id ? { ...t, syncStatus: 'SYNCED', lastSynced: 'Just Now', version: `1.0.${parseInt(t.version.split('.')[2]) + 1}` } : t));
            setSyncingId(null);
        }, 1500);
    };

    const handleRunMonteCarlo = () => {
        setSimLoading(true);
        setTimeout(() => {
            setMcResult({
                var95: (sumHoldings() * volatility * 1.65).toFixed(2),
                expectedShortfall: (sumHoldings() * volatility * 2.05).toFixed(2),
                avgProjected: (sumHoldings() * (1 + drift)).toFixed(2),
                success: true
            });
            setSimLoading(false);
        }, 1000);
    };

    const handleRunStressTest = () => {
        setSimLoading(true);
        setTimeout(() => {
            const base = sumHoldings();
            const drop = selectedShock === 'BLACK_SWAN_EVENTS' ? 0.50 : selectedShock === 'CRASH_SCENARIOS' ? 0.35 : 0.15;
            setStressResult({
                baseVal: base.toFixed(2),
                stressedVal: (base * (1 - drop)).toFixed(2),
                loss: (base * drop).toFixed(2),
                pctLoss: (drop * 100).toFixed(1)
            });
            setSimLoading(false);
        }, 1000);
    };

    const handleRunOptimization = () => {
        setSimLoading(true);
        setTimeout(() => {
            setOptResult({
                weights: { AAPL: '35.4%', MSFT: '42.1%', TSLA: '22.5%' },
                sharpe: 2.12,
                expectedReturn: '14.8%',
                variance: '4.8%'
            });
            setSimLoading(false);
        }, 1000);
    };

    const sumHoldings = () => 345000; // Mock total value count

    return (
        <div className="min-h-screen bg-slate-950 text-white p-6">
            {/* Header */}
            <div className="flex justify-between items-center mb-8 border-b border-slate-900 pb-5">
                <div>
                    <h1 className="text-3xl font-extrabold text-transparent bg-clip-text bg-gradient-to-r from-blue-400 via-indigo-400 to-purple-400">
                        Digital Twin & Decision Intelligence
                    </h1>
                    <p className="text-slate-400 text-sm mt-1">
                        Enterprise isolated simulation, stress modeling and scenario portfolio optimizer.
                    </p>
                </div>
                <div className="flex items-center gap-2 bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 px-3 py-1.5 rounded-full text-xs font-semibold">
                    <span className="h-2 w-2 rounded-full bg-emerald-500 animate-pulse"></span>
                    Simulation Sandbox Isolated
                </div>
            </div>

            {/* Tabs */}
            <div className="flex gap-4 mb-6 border-b border-slate-900 pb-2">
                <button
                    onClick={() => setActiveTab('twins')}
                    className={`flex items-center gap-2 pb-2 text-sm font-semibold transition-all border-b-2 ${activeTab === 'twins'
                            ? 'border-indigo-500 text-indigo-400'
                            : 'border-transparent text-slate-400 hover:text-slate-200'
                        }`}
                >
                    <Cpu size={16} />
                    Digital Twins ({twins.length})
                </button>
                <button
                    onClick={() => setActiveTab('montecarlo')}
                    className={`flex items-center gap-2 pb-2 text-sm font-semibold transition-all border-b-2 ${activeTab === 'montecarlo'
                            ? 'border-indigo-500 text-indigo-400'
                            : 'border-transparent text-slate-400 hover:text-slate-200'
                        }`}
                >
                    <Sliders size={16} />
                    Monte Carlo Explorer
                </button>
                <button
                    onClick={() => setActiveTab('stress')}
                    className={`flex items-center gap-2 pb-2 text-sm font-semibold transition-all border-b-2 ${activeTab === 'stress'
                            ? 'border-indigo-500 text-indigo-400'
                            : 'border-transparent text-slate-400 hover:text-slate-200'
                        }`}
                >
                    <ShieldAlert size={16} />
                    Stress Testing
                </button>
                <button
                    onClick={() => setActiveTab('decisions')}
                    className={`flex items-center gap-2 pb-2 text-sm font-semibold transition-all border-b-2 ${activeTab === 'decisions'
                            ? 'border-indigo-500 text-indigo-400'
                            : 'border-transparent text-slate-400 hover:text-slate-200'
                        }`}
                >
                    <Zap size={16} />
                    Decision Intelligence
                </button>
            </div>

            {/* Tab Contents */}
            {activeTab === 'twins' && (
                <div className="grid gap-6">
                    <div className="grid md:grid-cols-2 gap-6">
                        {twins.map(twin => (
                            <div key={twin.twin_id} className="bg-slate-900/50 border border-slate-900 rounded-xl p-5 hover:border-slate-800 transition-all">
                                <div className="flex justify-between items-start mb-4">
                                    <div>
                                        <span className="text-xs text-indigo-400 font-semibold uppercase tracking-wider bg-indigo-500/10 px-2 py-0.5 rounded">
                                            {twin.twin_type}
                                        </span>
                                        <h3 className="text-lg font-bold mt-2">{twin.name}</h3>
                                        <p className="text-slate-400 text-xs mt-1">{twin.description}</p>
                                    </div>
                                    <div className="text-right">
                                        <span className="text-xs text-slate-500">v{twin.version}</span>
                                    </div>
                                </div>

                                <div className="flex items-center justify-between border-t border-slate-800/80 pt-4 mt-4 text-xs">
                                    <div className="flex items-center gap-2">
                                        <span className={`h-2.5 w-2.5 rounded-full ${twin.syncStatus === 'SYNCED' ? 'bg-emerald-500' : 'bg-amber-500'}`}></span>
                                        <span className="text-slate-300 font-medium">
                                            {twin.syncStatus === 'SYNCED' ? 'Synced with Prod' : 'Out of Sync'}
                                        </span>
                                        <span className="text-slate-500">({twin.lastSynced})</span>
                                    </div>

                                    <button
                                        onClick={() => handleSyncTwin(twin.twin_id)}
                                        disabled={syncingId === twin.twin_id}
                                        className="flex items-center gap-1.5 bg-slate-800 hover:bg-slate-700 disabled:opacity-50 text-slate-300 px-3 py-1.5 rounded-md font-semibold transition"
                                    >
                                        <RefreshCw size={12} className={syncingId === twin.twin_id ? 'animate-spin' : ''} />
                                        {syncingId === twin.twin_id ? 'Syncing...' : 'Sync Now'}
                                    </button>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>
            )}

            {activeTab === 'montecarlo' && (
                <div className="grid md:grid-cols-3 gap-6">
                    {/* Controls */}
                    <div className="bg-slate-900/50 border border-slate-900 rounded-xl p-5 h-fit">
                        <h3 className="font-bold border-b border-slate-800 pb-3 mb-4 flex items-center gap-2">
                            <Sliders size={16} className="text-indigo-400" />
                            Projections Parameters
                        </h3>

                        <div className="grid gap-4 text-sm">
                            <div>
                                <label className="text-slate-400 text-xs block mb-1">Iterations count</label>
                                <input
                                    type="number"
                                    value={iterations}
                                    onChange={e => setIterations(parseInt(e.target.value))}
                                    className="w-full bg-slate-950 border border-slate-800 rounded px-3 py-2 text-white outline-none focus:border-indigo-500"
                                />
                            </div>

                            <div>
                                <label className="text-slate-400 text-xs block mb-1">Time Horizon (Days)</label>
                                <input
                                    type="number"
                                    value={days}
                                    onChange={e => setDays(parseInt(e.target.value))}
                                    className="w-full bg-slate-950 border border-slate-800 rounded px-3 py-2 text-white outline-none focus:border-indigo-500"
                                />
                            </div>

                            <div>
                                <label className="text-slate-400 text-xs block mb-1">Annual drift (μ)</label>
                                <input
                                    type="number"
                                    step="0.01"
                                    value={drift}
                                    onChange={e => setDrift(parseFloat(e.target.value))}
                                    className="w-full bg-slate-950 border border-slate-800 rounded px-3 py-2 text-white outline-none focus:border-indigo-500"
                                />
                            </div>

                            <div>
                                <label className="text-slate-400 text-xs block mb-1">Volatility (σ)</label>
                                <input
                                    type="number"
                                    step="0.01"
                                    value={volatility}
                                    onChange={e => setVolatility(parseFloat(e.target.value))}
                                    className="w-full bg-slate-950 border border-slate-800 rounded px-3 py-2 text-white outline-none focus:border-indigo-500"
                                />
                            </div>

                            <button
                                onClick={handleRunMonteCarlo}
                                disabled={simLoading}
                                className="w-full mt-2 bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white font-bold py-2 px-4 rounded transition flex items-center justify-center gap-2"
                            >
                                <Play size={14} />
                                {simLoading ? 'Simulating paths...' : 'Run Monte Carlo'}
                            </button>
                        </div>
                    </div>

                    {/* Results charting mock */}
                    <div className="md:col-span-2 bg-slate-900/50 border border-slate-900 rounded-xl p-5 flex flex-col justify-between min-h-[400px]">
                        <div>
                            <h3 className="font-bold border-b border-slate-800 pb-3 mb-4 flex items-center gap-2">
                                <TrendingUp size={16} className="text-indigo-400" />
                                Value Projections & Variance Envelope
                            </h3>

                            {!mcResult ? (
                                <div className="flex flex-col items-center justify-center h-48 text-slate-500 text-sm">
                                    <Activity size={32} className="mb-2 text-slate-600 animate-pulse" />
                                    Select parameters and launch projections.
                                </div>
                            ) : (
                                <div className="grid gap-6">
                                    {/* Stats */}
                                    <div className="grid grid-cols-3 gap-4">
                                        <div className="bg-slate-950 border border-slate-800/80 rounded-lg p-3 text-center">
                                            <span className="text-slate-500 text-xs block mb-1">Value at Risk 95%</span>
                                            <span className="text-lg font-bold text-amber-500">${parseFloat(mcResult.var95).toLocaleString()}</span>
                                        </div>
                                        <div className="bg-slate-950 border border-slate-800/80 rounded-lg p-3 text-center">
                                            <span className="text-slate-500 text-xs block mb-1">Expected Shortfall</span>
                                            <span className="text-lg font-bold text-rose-500">${parseFloat(mcResult.expectedShortfall).toLocaleString()}</span>
                                        </div>
                                        <div className="bg-slate-950 border border-slate-800/80 rounded-lg p-3 text-center">
                                            <span className="text-slate-500 text-xs block mb-1">Projected Mean Value</span>
                                            <span className="text-lg font-bold text-emerald-500">${parseFloat(mcResult.avgProjected).toLocaleString()}</span>
                                        </div>
                                    </div>

                                    {/* Chart simulation layout */}
                                    <div className="bg-slate-950 border border-slate-800 rounded p-4 h-44 relative flex items-end overflow-hidden">
                                        <span className="absolute left-2 top-2 text-[10px] text-slate-600 font-mono">Simulated paths trajectory envelope</span>
                                        {/* Visualizing 3 paths limits */}
                                        <div className="w-full h-full flex items-end select-none opacity-80 pt-6">
                                            <svg viewBox="0 0 100 50" className="w-full h-full text-indigo-500 overflow-visible">
                                                {/* Upper envelope */}
                                                <path d="M 0 45 Q 30 25 50 15 T 100 5" fill="none" stroke="currentColor" strokeWidth="1.5" />
                                                {/* Mean Projection */}
                                                <path d="M 0 45 Q 30 35 50 30 T 100 25" fill="none" stroke="#10b981" strokeWidth="2.0" />
                                                {/* Downside trajectory */}
                                                <path d="M 0 45 Q 30 42 50 43 T 100 48" fill="none" stroke="#f43f5e" strokeWidth="1.5" />
                                            </svg>
                                        </div>
                                    </div>
                                </div>
                            )}
                        </div>

                        <div className="text-slate-500 text-[10px] mt-4 border-t border-slate-800/50 pt-2 flex justify-between">
                            <span>Reproduced with random seed 42</span>
                            <span>All outputs isolated from live brokers</span>
                        </div>
                    </div>
                </div>
            )}

            {activeTab === 'stress' && (
                <div className="grid md:grid-cols-3 gap-6">
                    <div className="bg-slate-900/50 border border-slate-900 rounded-xl p-5 h-fit">
                        <h3 className="font-bold border-b border-slate-800 pb-3 mb-4 flex items-center gap-2">
                            <ShieldAlert size={16} className="text-indigo-400" />
                            Shock Scenario Trigger
                        </h3>

                        <div className="grid gap-4 text-sm">
                            <div className="grid gap-2">
                                {[
                                    { value: 'CRASH_SCENARIOS', label: '2008 Equity Crash (-35%)' },
                                    { value: 'BLACK_SWAN_EVENTS', label: 'Systemic Failure event (-50%)' },
                                    { value: 'HIGH_VOLATILITY', label: 'Spike volatility (VIX > 50)' },
                                    { value: 'LIQUIDITY_CRISIS', label: 'Severe liquidity crunch (-15%)' }
                                ].map(item => (
                                    <label
                                        key={item.value}
                                        className={`flex items-center gap-2 border border-slate-800 hover:border-slate-700 cursor-pointer rounded p-3 transition ${selectedShock === item.value ? 'bg-indigo-650/10 border-indigo-600' : 'bg-slate-950/40'
                                            }`}
                                    >
                                        <input
                                            type="radio"
                                            name="shock"
                                            value={item.value}
                                            checked={selectedShock === item.value}
                                            onChange={() => setSelectedShock(item.value)}
                                            className="accent-indigo-500"
                                        />
                                        <span>{item.label}</span>
                                    </label>
                                ))}
                            </div>

                            <button
                                onClick={handleRunStressTest}
                                disabled={simLoading}
                                className="w-full mt-2 bg-rose-600 hover:bg-rose-500 disabled:opacity-50 text-white font-bold py-2.5 px-4 rounded transition flex items-center justify-center gap-2"
                            >
                                <AlertTriangle size={14} />
                                {simLoading ? 'Injecting market shock...' : 'Trigger Shock Simulation'}
                            </button>
                        </div>
                    </div>

                    <div className="md:col-span-2 bg-slate-900/50 border border-slate-900 rounded-xl p-5 min-h-[300px]">
                        <h3 className="font-bold border-b border-slate-800 pb-3 mb-4 flex items-center gap-2">
                            <ShieldAlert size={16} className="text-rose-400" />
                            Drawdown & Capital Loss Analysis
                        </h3>

                        {!stressResult ? (
                            <div className="flex flex-col items-center justify-center h-48 text-slate-500 text-sm">
                                <AlertTriangle size={32} className="mb-2 text-slate-600" />
                                Select shock scenario and trigger stress test.
                            </div>
                        ) : (
                            <div className="grid gap-6">
                                <div className="bg-rose-500/10 border border-rose-500/20 text-rose-400 rounded-lg p-4 flex items-start gap-3">
                                    <AlertTriangle className="mt-0.5 shrink-0" size={18} />
                                    <div>
                                        <h4 className="font-bold text-sm">Warning: Severe Assets Degradation Detected</h4>
                                        <p className="text-xs mt-1 opacity-90">
                                            Under the simulated test conditions, portfolio experienced a drop of {stressResult.pctLoss}%, totaling a loss of ${parseFloat(stressResult.loss).toLocaleString()}.
                                        </p>
                                    </div>
                                </div>

                                <div className="grid grid-cols-2 gap-4">
                                    <div className="bg-slate-950 border border-slate-800 p-4 rounded-lg">
                                        <span className="text-slate-500 text-xs block mb-1">Pre-Shock Valuation</span>
                                        <span className="text-xl font-bold">${parseFloat(stressResult.baseVal).toLocaleString()}</span>
                                    </div>
                                    <div className="bg-slate-950 border border-slate-800 p-4 rounded-lg">
                                        <span className="text-slate-500 text-xs block mb-1">Post-Shock Stressed Valuation</span>
                                        <span className="text-xl font-bold text-rose-400">${parseFloat(stressResult.stressedVal).toLocaleString()}</span>
                                    </div>
                                </div>

                                <div className="border border-slate-800 rounded-lg p-4 bg-slate-950/50">
                                    <h4 className="text-xs font-semibold text-slate-400 uppercase tracking-widest mb-2">Automated hedging proposal</h4>
                                    <p className="text-xs text-slate-300 leading-normal">
                                        Re-allocate 15% of technology equity holdings to gold/cash equivalents and configure options dynamic puts hedges triggers to prevent liquidations below target buffers.
                                    </p>
                                </div>
                            </div>
                        )}
                    </div>
                </div>
            )}

            {activeTab === 'decisions' && (
                <div className="grid md:grid-cols-3 gap-6">
                    <div className="bg-slate-900/50 border border-slate-900 rounded-xl p-5 h-fit text-sm">
                        <h3 className="font-bold border-b border-slate-800 pb-3 mb-4 flex items-center gap-2">
                            <Zap size={16} className="text-indigo-400" />
                            Optimization controls
                        </h3>

                        <div className="grid gap-4">
                            <div>
                                <label className="text-slate-400 text-xs block mb-1">Objective function criteria</label>
                                <select className="w-full bg-slate-950 border border-slate-800 rounded px-3 py-2 text-white outline-none">
                                    <option>Sharpe Ratio Maximization</option>
                                    <option>Minimum Variance constraints</option>
                                    <option>Capital Preservation limits</option>
                                </select>
                            </div>

                            <button
                                onClick={handleRunOptimization}
                                disabled={simLoading}
                                className="w-full mt-2 bg-emerald-600 hover:bg-emerald-500 disabled:opacity-50 text-white font-bold py-2.5 px-4 rounded transition flex items-center justify-center gap-2"
                            >
                                <CheckCircle2 size={14} />
                                {simLoading ? 'Optimizing weights...' : 'Run Allocations Optimizer'}
                            </button>
                        </div>
                    </div>

                    <div className="md:col-span-2 bg-slate-900/50 border border-slate-900 rounded-xl p-5 min-h-[300px]">
                        <h3 className="font-bold border-b border-slate-800 pb-3 mb-4 flex items-center gap-2">
                            <CheckCircle2 size={16} className="text-emerald-400" />
                            Allocation Recommendations & Sensitivity Analyst
                        </h3>

                        {!optResult ? (
                            <div className="flex flex-col items-center justify-center h-48 text-slate-500 text-sm">
                                <CheckCircle2 size={32} className="mb-2 text-slate-600" />
                                Run allocations optimizer to build recommendation profiles.
                            </div>
                        ) : (
                            <div className="grid gap-6">
                                <div className="grid grid-cols-3 gap-4">
                                    <div className="bg-slate-950 border border-slate-800 p-4 rounded-lg text-center">
                                        <span className="text-slate-500 text-xs block mb-1">Expected Sharpe</span>
                                        <span className="text-lg font-bold text-emerald-400">{optResult.sharpe}</span>
                                    </div>
                                    <div className="bg-slate-950 border border-slate-800 p-4 rounded-lg text-center">
                                        <span className="text-slate-500 text-xs block mb-1">Expected returns</span>
                                        <span className="text-lg font-bold text-emerald-500">{optResult.expectedReturn}</span>
                                    </div>
                                    <div className="bg-slate-950 border border-slate-800 p-4 rounded-lg text-center">
                                        <span className="text-slate-500 text-xs block mb-1">Expected Variance</span>
                                        <span className="text-lg font-bold text-slate-400">{optResult.variance}</span>
                                    </div>
                                </div>

                                <div>
                                    <h4 className="text-xs font-semibold text-slate-400 uppercase tracking-widest mb-3">Optimal target weight configurations</h4>
                                    <div className="grid gap-3">
                                        {Object.entries(optResult.weights).map(([sym, w]: [string, any]) => (
                                            <div key={sym} className="flex justify-between items-center bg-slate-950 border border-slate-800/80 px-4 py-2.5 rounded text-sm">
                                                <span className="font-bold">{sym}</span>
                                                <div className="flex items-center gap-3">
                                                    <div className="w-24 bg-slate-800 h-2 rounded-full overflow-hidden">
                                                        <div className="bg-indigo-500 h-full" style={{ width: w }}></div>
                                                    </div>
                                                    <span className="text-slate-300 font-semibold">{w}</span>
                                                </div>
                                            </div>
                                        ))}
                                    </div>
                                </div>

                                <div className="bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 px-4 py-3 rounded-lg text-xs leading-normal">
                                    <strong>Decision Intelligence recommendation:</strong> Capital efficiency increased by {optResult.sharpe >= 2 ? '15%' : '5%'} through this adjustment. Allocating weights according to this model yields optimal returns under standard scenarios.
                                </div>
                            </div>
                        )}
                    </div>
                </div>
            )}
        </div>
    );
}
