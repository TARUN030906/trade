"use client";

import React, { useState, useEffect } from "react";
import { ShieldCheck, ToggleLeft, ToggleRight, Save, Key } from "lucide-react";

interface PolicyManagerProps {
    policy: any;
    onUpdatePolicy: (newConfig: any) => Promise<void>;
}

export function PolicyManager({ policy, onUpdatePolicy }: PolicyManagerProps) {
    const [name, setName] = useState("Corporate Risk Rules");
    const [maxPosSize, setMaxPosSize] = useState(0.20);
    const [maxDailyLoss, setMaxDailyLoss] = useState(0.05);
    const [maxDrawdown, setMaxDrawdown] = useState(0.15);
    const [maxSector, setMaxSector] = useState(0.30);
    const [maxLeverage, setMaxLeverage] = useState(3.0);
    const [maxPositions, setMaxPositions] = useState(10);
    const [isSubmitting, setIsSubmitting] = useState(false);

    useEffect(() => {
        if (policy) {
            setName(policy.name || "Corporate Risk Rules");
            setMaxPosSize(policy.max_position_size ?? 0.20);
            setMaxDailyLoss(policy.max_daily_loss_pct ?? 0.05);
            setMaxDrawdown(policy.max_drawdown_pct ?? 0.15);
            setMaxSector(policy.max_sector_exposure_pct ?? 0.30);
            setMaxLeverage(policy.max_leverage ?? 3.0);
            setMaxPositions(policy.max_concurrent_positions ?? 10);
        }
    }, [policy]);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setIsSubmitting(true);
        try {
            await onUpdatePolicy({
                name,
                max_position_size: maxPosSize,
                max_daily_loss_pct: maxDailyLoss,
                max_portfolio_loss_pct: maxDrawdown * 1.5, // implicit portfolio loss rule
                max_drawdown_pct: maxDrawdown,
                max_sector_exposure_pct: maxSector,
                max_leverage: maxLeverage,
                max_concurrent_positions: maxPositions,
            });
        } finally {
            setIsSubmitting(false);
        }
    };

    return (
        <div className="rounded-2xl border border-zinc-800 bg-zinc-950/20 p-6 backdrop-blur-md">
            <h3 className="text-sm font-medium text-zinc-400 uppercase tracking-wider flex items-center gap-2">
                <ShieldCheck className="h-4 w-4 text-emerald-400" />
                <span>Enterprise Risk Limit Policies</span>
            </h3>
            <p className="text-xs text-zinc-500 mt-1">
                Configure boundary limits enforced by the governance engine on strategies
            </p>

            <form onSubmit={handleSubmit} className="mt-6 space-y-4 text-xs">
                {/* Name */}
                <div className="space-y-1">
                    <label className="text-zinc-500 font-medium">Policy Name</label>
                    <input
                        type="text"
                        value={name}
                        onChange={(e) => setName(e.target.value)}
                        className="w-full rounded-lg border border-zinc-800 bg-zinc-900/60 p-2.5 text-zinc-200 outline-none focus:border-emerald-500"
                    />
                </div>

                {/* Sliders grid */}
                <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                    {/* Max position size */}
                    <div className="space-y-1.5 rounded-xl border border-zinc-900 bg-zinc-900/20 p-3">
                        <div className="flex justify-between">
                            <span className="text-zinc-500">Max Asset Size</span>
                            <span className="font-semibold text-zinc-300">{(maxPosSize * 100).toFixed(0)}%</span>
                        </div>
                        <input
                            type="range"
                            min="0.05"
                            max="0.50"
                            step="0.05"
                            value={maxPosSize}
                            onChange={(e) => setMaxPosSize(parseFloat(e.target.value))}
                            className="w-full accent-emerald-500 cursor-pointer"
                        />
                    </div>

                    {/* Max Daily Loss */}
                    <div className="space-y-1.5 rounded-xl border border-zinc-900 bg-zinc-900/20 p-3">
                        <div className="flex justify-between">
                            <span className="text-zinc-500">Max Daily Loss</span>
                            <span className="font-semibold text-zinc-300">{(maxDailyLoss * 100).toFixed(0)}%</span>
                        </div>
                        <input
                            type="range"
                            min="0.01"
                            max="0.15"
                            step="0.01"
                            value={maxDailyLoss}
                            onChange={(e) => setMaxDailyLoss(parseFloat(e.target.value))}
                            className="w-full accent-emerald-500 cursor-pointer"
                        />
                    </div>

                    {/* Max DD */}
                    <div className="space-y-1.5 rounded-xl border border-zinc-900 bg-zinc-900/20 p-3">
                        <div className="flex justify-between">
                            <span className="text-zinc-500">Max Drawdown</span>
                            <span className="font-semibold text-zinc-300">{(maxDrawdown * 100).toFixed(0)}%</span>
                        </div>
                        <input
                            type="range"
                            min="0.05"
                            max="0.30"
                            step="0.01"
                            value={maxDrawdown}
                            onChange={(e) => setMaxDrawdown(parseFloat(e.target.value))}
                            className="w-full accent-emerald-500 cursor-pointer"
                        />
                    </div>

                    {/* Max Sector size */}
                    <div className="space-y-1.5 rounded-xl border border-zinc-900 bg-zinc-900/20 p-3">
                        <div className="flex justify-between">
                            <span className="text-zinc-500">Max Sector Exposure</span>
                            <span className="font-semibold text-zinc-300">{(maxSector * 100).toFixed(0)}%</span>
                        </div>
                        <input
                            type="range"
                            min="0.10"
                            max="0.60"
                            step="0.05"
                            value={maxSector}
                            onChange={(e) => setMaxSector(parseFloat(e.target.value))}
                            className="w-full accent-emerald-500 cursor-pointer"
                        />
                    </div>

                    {/* Leverage */}
                    <div className="space-y-1.5 rounded-xl border border-zinc-900 bg-zinc-900/20 p-3">
                        <div className="flex justify-between">
                            <span className="text-zinc-500">Max Gross Leverage</span>
                            <span className="font-semibold text-zinc-300">{maxLeverage.toFixed(1)}x</span>
                        </div>
                        <input
                            type="range"
                            min="1.0"
                            max="6.0"
                            step="0.5"
                            value={maxLeverage}
                            onChange={(e) => setMaxLeverage(parseFloat(e.target.value))}
                            className="w-full accent-emerald-500 cursor-pointer"
                        />
                    </div>

                    {/* Concurrent positions */}
                    <div className="space-y-1.5 rounded-xl border border-zinc-900 bg-zinc-900/20 p-3">
                        <div className="flex justify-between">
                            <span className="text-zinc-500">Max Open Positions</span>
                            <span className="font-semibold text-zinc-300">{maxPositions}</span>
                        </div>
                        <input
                            type="range"
                            min="2"
                            max="30"
                            step="1"
                            value={maxPositions}
                            onChange={(e) => setMaxPositions(parseInt(e.target.value))}
                            className="w-full accent-emerald-500 cursor-pointer"
                        />
                    </div>
                </div>

                {/* Submit */}
                <button
                    type="submit"
                    disabled={isSubmitting}
                    className="flex w-full items-center justify-center gap-2 rounded-xl bg-zinc-100 hover:bg-zinc-200 active:bg-zinc-300 text-zinc-950 font-bold px-4 py-3 transition-colors disabled:opacity-50"
                >
                    <Save className="h-3.5 w-3.5" />
                    <span>{isSubmitting ? "Saving Rules..." : "Deploy Active Policy"}</span>
                </button>
            </form>
        </div>
    );
}
