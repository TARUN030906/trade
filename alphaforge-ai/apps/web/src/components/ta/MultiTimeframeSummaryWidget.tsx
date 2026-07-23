"use client";

import React, { useEffect, useState } from "react";
import { ArrowUpRight, ArrowDownRight, Activity, TrendingUp, TrendingDown, Gauge } from "lucide-react";

interface MultiTimeframeData {
    timeframe: string;
    trend: "bullish" | "bearish" | "ranging";
    trendStrength: "Weak" | "Developing" | "Strong" | "Very Strong";
    rsi: number;
    macd: string; // "bullish_crossover", "bearish_crossover", or "neutral"
    supertrend: "bullish" | "bearish";
}

interface MultiTimeframeSummaryWidgetProps {
    symbol: string;
}

export default function MultiTimeframeSummaryWidget({ symbol }: MultiTimeframeSummaryWidgetProps) {
    const [data, setData] = useState<Record<string, MultiTimeframeData>>({});
    const [loading, setLoading] = useState(true);

    const timeframes = ["1m", "5m", "15m", "1h", "1d"];

    useEffect(() => {
        setLoading(true);
        // Simulate multi-timeframe dashboard indicators feed values (backed by WebSocket client in production)
        const interval = setInterval(() => {
            const generated: Record<string, MultiTimeframeData> = {};
            timeframes.forEach((tf) => {
                const trendRand = Math.random();
                const trend = trendRand > 0.6 ? "bullish" : trendRand > 0.2 ? "bearish" : "ranging";
                const rsiVal = 30 + Math.random() * 45;

                generated[tf] = {
                    timeframe: tf,
                    trend,
                    trendStrength: Math.random() > 0.5 ? "Strong" : "Developing",
                    rsi: rsiVal,
                    macd: Math.random() > 0.85 ? "bullish_crossover" : Math.random() > 0.85 ? "bearish_crossover" : "neutral",
                    supertrend: trend === "bullish" ? "bullish" : "bearish"
                };
            });
            setData(generated);
            setLoading(false);
        }, 1200);

        return () => clearInterval(interval);
    }, [symbol]);

    const getTrendColor = (trend: string) => {
        if (trend === "bullish") return "text-emerald-400 bg-emerald-500/10";
        if (trend === "bearish") return "text-rose-400 bg-rose-500/10";
        return "text-slate-400 bg-slate-500/10";
    };

    const getRsiColor = (rsi: number) => {
        if (rsi > 70) return "text-rose-400 font-bold";
        if (rsi < 30) return "text-emerald-400 font-bold";
        return "text-slate-200";
    };

    return (
        <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-5 backdrop-blur-md">
            <div className="mb-4 flex items-center justify-between">
                <div className="flex items-center gap-2">
                    <Gauge className="h-5 w-5 text-indigo-400" />
                    <h3 className="font-semibold text-slate-100">Multi-Timeframe Trend Panel ({symbol})</h3>
                </div>
                <span className="text-xs text-slate-400 font-mono uppercase bg-slate-800 px-2 py-0.5 rounded">
                    Real-time
                </span>
            </div>

            {loading ? (
                <div className="flex h-32 items-center justify-center text-sm text-slate-400">
                    <Activity className="h-5 w-5 animate-pulse text-indigo-400 mr-2" />
                    Calculating central indicators...
                </div>
            ) : (
                <div className="grid grid-cols-5 gap-3">
                    {timeframes.map((tf) => {
                        const tfData = data[tf];
                        if (!tfData) return null;
                        return (
                            <div
                                key={tf}
                                className="relative flex flex-col justify-between rounded-lg border border-slate-800 bg-slate-950/40 p-3 hover:border-slate-700 transition"
                            >
                                <div>
                                    <div className="flex items-center justify-between mb-2">
                                        <span className="text-xs font-mono font-bold text-slate-400">{tf}</span>
                                        <span className={`text-[10px] px-1.5 py-0.5 rounded uppercase font-semibold ${getTrendColor(tfData.trend)}`}>
                                            {tfData.trend}
                                        </span>
                                    </div>

                                    <div className="space-y-2">
                                        <div className="flex items-center justify-between text-[11px]">
                                            <span className="text-slate-400">RSI (14)</span>
                                            <span className={getRsiColor(tfData.rsi)}>
                                                {tfData.rsi.toFixed(1)}
                                            </span>
                                        </div>

                                        <div className="flex items-center justify-between text-[11px]">
                                            <span className="text-slate-400">SuperTrend</span>
                                            <span className={tfData.supertrend === "bullish" ? "text-emerald-400" : "text-rose-400"}>
                                                {tfData.supertrend === "bullish" ? "Buy" : "Sell"}
                                            </span>
                                        </div>

                                        <div className="flex items-center justify-between text-[11px]">
                                            <span className="text-slate-400">Strength</span>
                                            <span className="text-slate-300 font-medium">{tfData.trendStrength}</span>
                                        </div>
                                    </div>
                                </div>

                                <div className="mt-3 border-t border-slate-800 pt-2 flex items-center justify-between text-[10px]">
                                    <span className="text-slate-400">MACD</span>
                                    {tfData.macd === "neutral" ? (
                                        <span className="text-slate-500">Hold</span>
                                    ) : tfData.macd === "bullish_crossover" ? (
                                        <span className="text-emerald-400 font-bold flex items-center">
                                            <ArrowUpRight className="h-3 w-3 mr-0.5" /> Golden
                                        </span>
                                    ) : (
                                        <span className="text-rose-400 font-bold flex items-center">
                                            <ArrowDownRight className="h-3 w-3 mr-0.5" /> Death
                                        </span>
                                    )}
                                </div>
                            </div>
                        );
                    })}
                </div>
            )}
        </div>
    );
}
