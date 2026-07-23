"use client";

import React, { useState } from "react";
import { useUIStore } from "../../store/uiStore";

export default function AlertsPlugin() {
    const { notifications, addNotification } = useUIStore();
    const [alertType, setAlertType] = useState("price");
    const [symbol, setSymbol] = useState("AAPL");
    const [threshold, setThreshold] = useState("180.00");

    const handleCreateAlert = (e: React.FormEvent) => {
        e.preventDefault();
        addNotification({
            title: "New Alert Configured",
            message: `System will notify when ${symbol} meets ${alertType} condition of ${threshold}.`,
            category: "alert"
        });
        alert(`Alert created for ${symbol} @ ${threshold}`);
    };

    return (
        <div className="flex-1 flex flex-col p-6 bg-slate-900/10 border border-white/5 rounded-2xl space-y-6">
            <div className="border-b border-white/5 pb-3">
                <h2 className="text-lg font-bold text-white uppercase tracking-wider">Alerts Desk Manager</h2>
                <p className="text-xs text-slate-450">Set up SMS, Email, and Push notifications triggers on price triggers and indicator overlays.</p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">

                {/* Left Creator Panel */}
                <form onSubmit={handleCreateAlert} className="bg-slate-950/40 p-4 border border-white/5 rounded-xl space-y-4">
                    <h3 className="text-xs font-bold text-white uppercase tracking-wider">Create Active Alert</h3>

                    <div className="space-y-1">
                        <label className="text-[10px] text-slate-400 uppercase">Alert Type</label>
                        <select
                            value={alertType}
                            onChange={(e) => setAlertType(e.target.value)}
                            className="w-full bg-slate-900 border border-white/5 rounded px-2.5 py-1.5 text-xs text-slate-200"
                        >
                            <option value="price">Price Threshold</option>
                            <option value="volume">Volume Surge</option>
                            <option value="rsi">RSI Excursion</option>
                        </select>
                    </div>

                    <div className="space-y-1">
                        <label className="text-[10px] text-slate-400 uppercase">Ticker</label>
                        <input
                            type="text"
                            required
                            value={symbol}
                            onChange={(e) => setSymbol(e.target.value)}
                            className="w-full bg-slate-900 border border-white/5 rounded px-2.5 py-1.5 text-xs text-white"
                        />
                    </div>

                    <div className="space-y-1">
                        <label className="text-[10px] text-slate-400 uppercase">Threshold Level</label>
                        <input
                            type="text"
                            required
                            value={threshold}
                            onChange={(e) => setThreshold(e.target.value)}
                            className="w-full bg-slate-900 border border-white/5 rounded px-2.5 py-1.5 text-xs text-white"
                        />
                    </div>

                    <button type="submit" className="w-full py-2 bg-blue-600 hover:bg-blue-700 text-white rounded text-xs font-bold uppercase transition-colors">
                        Deploy Trigger
                    </button>
                </form>

                {/* Right Active List Panel */}
                <div className="md:col-span-2 bg-slate-950/40 p-4 border border-white/5 rounded-xl space-y-3">
                    <h3 className="text-xs font-bold text-white uppercase tracking-wider">Deployed System Triggers</h3>
                    <div className="space-y-2 max-h-60 overflow-y-auto pr-1">
                        {notifications.filter(n => n.category === "alert").map((noti) => (
                            <div key={noti.id} className="flex justify-between items-center p-3 bg-slate-900/60 border border-white/5 rounded-lg text-xs">
                                <div>
                                    <div className="font-semibold text-slate-300">{noti.title}</div>
                                    <div className="text-[10px] text-slate-500 mt-0.5">{noti.message}</div>
                                </div>
                                <span className="text-[9px] bg-red-950/30 text-red-400 border border-red-900/40 px-2 py-0.5 rounded uppercase">
                                    Active
                                </span>
                            </div>
                        ))}
                    </div>
                </div>

            </div>
        </div>
    );
}
