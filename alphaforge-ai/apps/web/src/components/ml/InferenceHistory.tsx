"use client";

import React from "react";
import { History, CheckCircle, Clock } from "lucide-react";

interface InferenceHistoryProps {
    history: any[];
    onSelect: (pred: any) => void;
}

export function InferenceHistory({ history, onSelect }: InferenceHistoryProps) {
    return (
        <div className="rounded-2xl border border-zinc-800 bg-zinc-950/20 p-6 backdrop-blur-md">
            <h3 className="text-xs font-bold text-teal-400 uppercase tracking-widest flex items-center gap-2">
                <History className="h-4 w-4" />
                <span>Inference Logs & Prediction Auditing</span>
            </h3>
            <p className="text-[10px] text-zinc-500 mt-1">
                Auditing table listing immutable prediction snapshots, confidence ratings, and quality coefficients.
            </p>

            <div className="mt-6 overflow-x-auto">
                {history.length === 0 ? (
                    <div className="text-center py-6 text-xs text-zinc-650 border border-zinc-900/50 border-dashed rounded-xl">
                        Inference logs empty. Compute predictions to compile history.
                    </div>
                ) : (
                    <table className="w-full text-left text-xs border-collapse">
                        <thead>
                            <tr className="border-b border-zinc-900 pb-2 text-[10px] uppercase font-bold text-zinc-500 tracking-wider">
                                <th className="py-2">Timestamp</th>
                                <th className="py-2">Instrument</th>
                                <th className="py-2">Model Type</th>
                                <th className="py-2 text-right">Value</th>
                                <th className="py-2 text-right">Confidence</th>
                            </tr>
                        </thead>
                        <tbody className="divide-y divide-zinc-900/50">
                            {history.map((h, idx) => {
                                const dateStr = new Date(h.prediction_timestamp).toLocaleTimeString();

                                return (
                                    <tr
                                        key={idx}
                                        onClick={() => onSelect(h)}
                                        className="hover:bg-zinc-900/20 text-zinc-300 cursor-pointer transition-all"
                                    >
                                        <td className="py-3 font-mono text-zinc-400">{dateStr}</td>
                                        <td className="py-3 font-semibold text-zinc-200">{h.instrument_id}</td>
                                        <td className="py-3 text-zinc-400 text-[11px] font-mono">{h.model_id}</td>
                                        <td className="py-3 text-right font-mono text-cyan-400">{h.prediction_value.toFixed(4)}</td>
                                        <td className="py-3 text-right font-mono text-purple-400">
                                            {(h.confidence_score * 100).toFixed(0)}%
                                        </td>
                                    </tr>
                                );
                            })}
                        </tbody>
                    </table>
                )}
            </div>
        </div>
    );
}
