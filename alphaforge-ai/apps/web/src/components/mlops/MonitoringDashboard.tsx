"use client";

import React from "react";
import { Activity, Clock, ShieldAlert, BarChart3, Database } from "lucide-react";

interface MonitoringDashboardProps {
    metrics: {
        latency: number;
        accuracy: number;
        precision: number;
        recall: number;
        f1: number;
        auc: number;
        volume: number;
    };
}

export function MonitoringDashboard({ metrics }: MonitoringDashboardProps) {
    const telemetry = metrics || {
        latency: 12.4,
        accuracy: 0.81,
        precision: 0.83,
        recall: 0.79,
        f1: 0.81,
        auc: 0.84,
        volume: 14500
    };

    const statItems = [
        { title: "Avg Inference Latency", val: `${telemetry.latency.toFixed(1)} ms`, icon: Clock, color: "text-cyan-400" },
        { title: "F1 Score Metric", val: telemetry.f1.toFixed(3), icon: Activity, color: "text-teal-405 text-emerald-450" },
        { title: "ROC AUC Curve", val: telemetry.auc.toFixed(3), icon: BarChart3, color: "text-purple-400" },
        { title: "Daily Prediction Vol", val: telemetry.volume.toLocaleString(), icon: Database, color: "text-amber-500" }
    ];

    return (
        <div className="rounded-2xl border border-zinc-808 bg-zinc-950/20 p-6 backdrop-blur-md">
            <h3 className="text-xs font-bold text-cyan-400 uppercase tracking-widest flex items-center gap-2">
                <Activity className="h-4 w-4" />
                <span>Performance & Telemetry Monitor</span>
            </h3>
            <p className="text-[10px] text-zinc-500 mt-1">
                Tracks live endpoint validation statistics, compute overheads, and serving traffic volume.
            </p>

            {/* KPI stats Grid */}
            <div className="mt-5 grid grid-cols-2 gap-3">
                {statItems.map((item, idx) => {
                    const Icon = item.icon;
                    return (
                        <div key={idx} className="bg-zinc-900/10 border border-zinc-900 p-3.5 rounded-xl flex flex-col justify-between">
                            <span className="text-[9px] uppercase font-bold text-zinc-505 tracking-wide flex items-center gap-1">
                                <Icon className="h-3 w-3 text-zinc-600" />
                                <span>{item.title}</span>
                            </span>
                            <span className={`text-base font-mono font-bold mt-2 ${item.color}`}>
                                {item.val}
                            </span>
                        </div>
                    );
                })}
            </div>

            {/* Precision / recall table */}
            <div className="mt-5 bg-zinc-900/5 border border-zinc-900 rounded-xl p-4">
                <h4 className="text-[10px] uppercase font-bold text-zinc-400 font-mono">Detailed Model Quality metrics</h4>
                <div className="mt-3 grid grid-cols-3 gap-2 text-center text-xs font-mono">
                    <div className="bg-zinc-950 p-2.5 rounded-lg border border-zinc-900">
                        <div className="text-[8px] text-zinc-650 font-sans font-bold uppercase">Accuracy</div>
                        <div className="text-zinc-300 font-semibold mt-1">{(telemetry.accuracy * 100).toFixed(1)}%</div>
                    </div>
                    <div className="bg-zinc-950 p-2.5 rounded-lg border border-zinc-900">
                        <div className="text-[8px] text-zinc-650 font-sans font-bold uppercase">Precision</div>
                        <div className="text-zinc-300 font-semibold mt-1">{(telemetry.precision * 100).toFixed(1)}%</div>
                    </div>
                    <div className="bg-zinc-950 p-2.5 rounded-lg border border-zinc-900">
                        <div className="text-[8px] text-zinc-650 font-sans font-bold uppercase">Recall</div>
                        <div className="text-zinc-300 font-semibold mt-1">{(telemetry.recall * 100).toFixed(1)}%</div>
                    </div>
                </div>
            </div>
        </div>
    );
}
