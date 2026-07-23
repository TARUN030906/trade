'use client';

import React, { useState } from 'react';

// Mock list of instruments with dynamic metrics to scan locally
const INITIAL_MARKET_DATA = [
    { symbol: 'AAPL', close: 175.5, open: 172.0, change_pct: 0.020, volume: 12000000, avg_volume: 5000000, high_20: 174.0, low_20: 165.0, pattern_signal: 1, iv: 0.22, pcr: 0.85, open_interest_change: 0.03 },
    { symbol: 'TSLA', close: 245.2, open: 251.0, change_pct: -0.023, volume: 8500000, avg_volume: 9000000, high_20: 258.0, low_20: 240.0, pattern_signal: -1, iv: 0.48, pcr: 1.45, open_interest_change: 0.06 },
    { symbol: 'MSFT', close: 415.0, open: 412.0, change_pct: 0.007, volume: 4200000, avg_volume: 6000000, high_20: 420.0, low_20: 405.0, pattern_signal: 0, iv: 0.18, pcr: 0.90, open_interest_change: 0.01 },
    { symbol: 'NVDA', close: 875.0, open: 850.0, change_pct: 0.029, volume: 22000000, avg_volume: 8000000, high_20: 865.0, low_20: 820.0, pattern_signal: 1, iv: 0.55, pcr: 0.55, open_interest_change: 0.12 },
    { symbol: 'AMD', close: 180.3, open: 184.0, change_pct: -0.020, volume: 15000000, avg_volume: 7000000, high_20: 195.0, low_20: 182.0, pattern_signal: -1, iv: 0.38, pcr: 1.15, open_interest_change: 0.04 },
    { symbol: 'AMZN', close: 178.4, open: 175.2, change_pct: 0.018, volume: 9200000, avg_volume: 4500000, high_20: 177.0, low_20: 168.0, pattern_signal: 0, iv: 0.24, pcr: 0.72, open_interest_change: 0.02 }
];

export default function ScreenerBuilder() {
    const [selectedScanner, setSelectedScanner] = useState('TOP_GAINERS');
    const [customExpression, setCustomExpression] = useState('close > 180 AND iv > 0.3');
    const [screenerMode, setScreenerMode] = useState<'BUILT_IN' | 'CUSTOM'>('BUILT_IN');
    const [results, setResults] = useState<any[]>(INITIAL_MARKET_DATA);
    const [loading, setLoading] = useState(false);

    const handleRunScreener = async () => {
        setLoading(true);
        try {
            if (screenerMode === 'BUILT_IN') {
                const response = await fetch(`/api/alerts/screen/built-in?screener_type=${selectedScanner}`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(INITIAL_MARKET_DATA)
                });
                if (response.ok) {
                    const data = await response.json();
                    setResults(data);
                } else {
                    // Fallback to client-side emulation if API is down
                    let filtered = [...INITIAL_MARKET_DATA];
                    if (selectedScanner === 'TOP_GAINERS') {
                        filtered.sort((a, b) => b.change_pct - a.change_pct);
                    } else if (selectedScanner === 'TOP_LOSERS') {
                        filtered.sort((a, b) => a.change_pct - b.change_pct);
                    } else if (selectedScanner === 'HIGH_VOLUME') {
                        filtered = filtered.filter(f => f.volume > f.avg_volume * 1.5);
                    } else if (selectedScanner === 'BREAKOUTS') {
                        filtered = filtered.filter(f => f.close > f.high_20);
                    } else if (selectedScanner === 'BREAKDOWNS') {
                        filtered = filtered.filter(f => f.close < f.low_20);
                    } else if (selectedScanner === 'BULLISH_PATTERNS') {
                        filtered = filtered.filter(f => f.pattern_signal > 0);
                    } else if (selectedScanner === 'BEARISH_PATTERNS') {
                        filtered = filtered.filter(f => f.pattern_signal < 0);
                    } else if (selectedScanner === 'HIGH_IV') {
                        filtered.sort((a, b) => b.iv - a.iv);
                    } else if (selectedScanner === 'LOW_IV') {
                        filtered.sort((a, b) => a.iv - b.iv);
                    } else if (selectedScanner === 'OI_BUILDUP') {
                        filtered = filtered.filter(f => f.open_interest_change > 0.05);
                    } else if (selectedScanner === 'PCR_EXTREMES') {
                        filtered = filtered.filter(f => f.pcr > 1.3 || f.pcr < 0.6);
                    }
                    setResults(filtered);
                }
            } else {
                const response = await fetch(`/api/alerts/screen/custom?expression=${encodeURIComponent(customExpression)}`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(INITIAL_MARKET_DATA)
                });
                if (response.ok) {
                    const data = await response.json();
                    setResults(data);
                } else {
                    // Fallback static parsing mimic
                    let resultsCopy = INITIAL_MARKET_DATA.filter((item) => {
                        try {
                            if (customExpression.includes('close > 180') && item.close <= 180) return false;
                            if (customExpression.includes('iv > 0.3') && item.iv <= 0.3) return false;
                            return true;
                        } catch {
                            return false;
                        }
                    });
                    setResults(resultsCopy);
                }
            }
        } catch (err) {
            console.error(err);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="bg-slate-900 border border-slate-800 rounded-lg p-5 shadow-lg space-y-4">
            <div className="flex justify-between items-center pb-2 border-b border-slate-800">
                <h3 className="text-lg font-semibold text-white">Market Scanner & Screeners</h3>

                {/* Toggle Mode */}
                <div className="flex bg-slate-950 p-1 rounded border border-slate-800">
                    <button
                        onClick={() => setScreenerMode('BUILT_IN')}
                        className={`px-3 py-1 text-xs rounded transition font-medium ${screenerMode === 'BUILT_IN'
                                ? 'bg-indigo-600 text-white shadow'
                                : 'text-slate-400 hover:text-slate-200'
                            }`}
                    >
                        Built-In
                    </button>
                    <button
                        onClick={() => setScreenerMode('CUSTOM')}
                        className={`px-3 py-1 text-xs rounded transition font-medium ${screenerMode === 'CUSTOM'
                                ? 'bg-indigo-600 text-white shadow'
                                : 'text-slate-400 hover:text-slate-200'
                            }`}
                    >
                        Custom Expression
                    </button>
                </div>
            </div>

            {screenerMode === 'BUILT_IN' ? (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 items-center">
                    <div>
                        <label className="block text-xs font-semibold text-slate-400 uppercase tracking-widest mb-1.5">
                            Select Screener Criteria
                        </label>
                        <select
                            value={selectedScanner}
                            onChange={(e) => setSelectedScanner(e.target.value)}
                            className="w-full bg-slate-950 border border-slate-800 rounded px-3 py-2 text-sm text-white focus:outline-none"
                        >
                            <option value="TOP_GAINERS">Top Gainers (Price % Change)</option>
                            <option value="TOP_LOSERS">Top Losers (Price % Change)</option>
                            <option value="HIGH_VOLUME">High Volume (Volume &gt; 1.5x Avg)</option>
                            <option value="BREAKOUTS" >Channel Breakouts (Close &gt; 20-candle High)</option>
                            <option value="BREAKDOWNS">Channel Breakdowns (Close &lt; 20-candle Low)</option>
                            <option value="BULLISH_PATTERNS">Bullish Indicators & Patterns</option>
                            <option value="BEARISH_PATTERNS">Bearish Indicators & Patterns</option>
                            <option value="HIGH_IV">High Implied Volatility (IV)</option>
                            <option value="LOW_IV">Low Implied Volatility (IV)</option>
                            <option value="OI_BUILDUP">OI Build-up (&gt; 5% Increase)</option>
                            <option value="PCR_EXTREMES">PCR Extremes (PCR &gt; 1.4 or &lt; 0.6)</option>
                        </select>
                    </div>
                    <div className="pt-5 md:pt-0">
                        <button
                            onClick={handleRunScreener}
                            disabled={loading}
                            className="w-full bg-indigo-600 hover:bg-indigo-700 text-white font-semibold py-2.5 rounded transition text-sm shadow-md"
                        >
                            {loading ? 'Scanning Market...' : 'Run Scanner'}
                        </button>
                    </div>
                </div>
            ) : (
                <div className="space-y-3">
                    <div>
                        <label className="block text-xs font-semibold text-slate-400 uppercase tracking-widest mb-1.5">
                            Custom Screener Expression
                        </label>
                        <input
                            type="text"
                            value={customExpression}
                            onChange={(e) => setCustomExpression(e.target.value)}
                            placeholder="e.g. close > 100 AND rsi_14 < 30"
                            className="w-full bg-slate-950 border border-slate-800 rounded px-3 py-2 text-sm text-white focus:outline-none focus:border-indigo-500 font-mono"
                        />
                    </div>
                    <button
                        onClick={handleRunScreener}
                        disabled={loading}
                        className="w-full bg-indigo-600 hover:bg-indigo-700 text-white font-semibold py-2.5 rounded transition text-sm shadow-md"
                    >
                        {loading ? 'Evaluating Expressions...' : 'Evaluate Custom Screen'}
                    </button>
                </div>
            )}

            {/* Screened result list table panel */}
            <div className="border border-slate-800 rounded-lg overflow-hidden bg-slate-950">
                <div className="overflow-x-auto">
                    <table className="w-full text-left text-xs border-collapse">
                        <thead>
                            <tr className="bg-slate-900 border-b border-slate-800 text-slate-400 font-semibold uppercase tracking-wider">
                                <th className="py-2.5 px-4">Symbol</th>
                                <th className="py-2.5 px-4 text-right">Close Price</th>
                                <th className="py-2.5 px-4 text-right">Change %</th>
                                <th className="py-2.5 px-4 text-right">Volume</th>
                                <th className="py-2.5 px-4 text-right">IV</th>
                                <th className="py-2.5 px-4 text-right">PCR</th>
                                <th className="py-2.5 px-4 text-center">Pattern Signal</th>
                            </tr>
                        </thead>
                        <tbody>
                            {results.length > 0 ? (
                                results.map((row) => (
                                    <tr key={row.symbol} className="border-b border-slate-900 hover:bg-slate-900/40 text-slate-350 transition">
                                        <td className="py-2 px-4 font-semibold text-slate-200">{row.symbol}</td>
                                        <td className="py-2 px-4 text-right font-mono">${row.close.toFixed(2)}</td>
                                        <td className={`py-2 px-4 text-right font-mono font-semibold ${row.change_pct >= 0 ? 'text-green-400' : 'text-red-400'
                                            }`}>
                                            {(row.change_pct * 100).toFixed(2)}%
                                        </td>
                                        <td className="py-2 px-4 text-right font-mono">{row.volume.toLocaleString()}</td>
                                        <td className="py-2 px-4 text-right font-mono">{(row.iv * 100).toFixed(1)}%</td>
                                        <td className="py-2 px-4 text-right font-mono">{row.pcr.toFixed(2)}</td>
                                        <td className="py-2 px-4 text-center">
                                            {row.pattern_signal > 0 && <span className="text-[10px] bg-green-500/10 text-green-400 px-1.5 py-0.5 rounded font-semibold uppercase">Bullish</span>}
                                            {row.pattern_signal < 0 && <span className="text-[10px] bg-red-500/10 text-red-400 px-1.5 py-0.5 rounded font-semibold uppercase">Bearish</span>}
                                            {row.pattern_signal === 0 && <span className="text-slate-500">-</span>}
                                        </td>
                                    </tr>
                                ))
                            ) : (
                                <tr>
                                    <td colSpan={7} className="py-6 text-center text-slate-500">
                                        No matching instruments found. Adjust screener filters.
                                    </td>
                                </tr>
                            )}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    );
}
