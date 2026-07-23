'use client';

import React, { useState, useEffect } from 'react';
import { AlertConfig, AlertOccurrence, AlertPriority } from '../../types/alert';

interface AlertCenterProps {
    configs: AlertConfig[];
    occurrences: AlertOccurrence[];
    onAcknowledge: (occId: string) => void;
    onSnooze: (occId: string, seconds: number) => void;
    onDeleteConfig: (configId: string) => void;
}

export default function AlertCenter({
    configs,
    occurrences,
    onAcknowledge,
    onSnooze,
    onDeleteConfig
}: AlertCenterProps) {
    const [selectedOccurrence, setSelectedOccurrence] = useState<AlertOccurrence | null>(null);

    const getPriorityStyle = (priority: AlertPriority) => {
        switch (priority) {
            case 'CRITICAL':
                return 'bg-red-500/10 text-red-400 border border-red-500/30';
            case 'HIGH':
                return 'bg-orange-500/10 text-orange-400 border border-orange-500/35';
            case 'MEDIUM':
                return 'bg-yellow-500/10 text-yellow-400 border border-yellow-500/30';
            case 'LOW':
                return 'bg-indigo-500/10 text-indigo-400 border border-indigo-500/30';
            default:
                return 'bg-slate-500/10 text-slate-400 border border-slate-700/50';
        }
    };

    const getStatusColor = (status: string) => {
        switch (status) {
            case 'TRIGGERED': return 'text-red-400';
            case 'ACKNOWLEDGED': return 'text-green-400';
            case 'SNOOZED': return 'text-orange-400';
            default: return 'text-slate-400';
        }
    };

    return (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

            {/* Active Rules List */}
            <div className="lg:col-span-1 bg-slate-900 border border-slate-800 rounded-lg p-5 shadow-lg space-y-4">
                <h3 className="text-md font-semibold text-white">Active Alert Rules</h3>

                {configs.length === 0 ? (
                    <p className="text-sm text-slate-500 italic">No active alert rules registered.</p>
                ) : (
                    <div className="space-y-2">
                        {configs.map((cfg) => (
                            <div
                                key={cfg.id}
                                className="p-3 bg-slate-950 rounded border border-slate-850 flex justify-between items-start group hover:border-slate-750 transition"
                            >
                                <div className="space-y-1">
                                    <h4 className="text-xs font-bold text-slate-200">{cfg.name}</h4>
                                    <code className="text-[10px] text-green-400 font-mono block">
                                        {cfg.expression}
                                    </code>
                                    <span className={`text-[10px] font-bold px-1.5 py-0.5 rounded inline-block ${getPriorityStyle(cfg.priority)}`}>
                                        {cfg.priority}
                                    </span>
                                </div>
                                <button
                                    onClick={() => onDeleteConfig(cfg.id)}
                                    className="bg-transparent hover:bg-red-500/20 text-slate-500 hover:text-red-400 text-xs px-2 py-1 rounded transition opacity-50 group-hover:opacity-100"
                                    title="Delete Alert Rule"
                                >
                                    Delete
                                </button>
                            </div>
                        ))}
                    </div>
                )}
            </div>

            {/* Occurrences Alert Feed */}
            <div className="lg:col-span-2 space-y-6">
                <div className="bg-slate-900 border border-slate-800 rounded-lg p-5 shadow-lg">
                    <div className="flex justify-between items-center pb-2 border-b border-slate-800 mb-4">
                        <h3 className="text-md font-semibold text-white">Trigger History & Live Feed</h3>
                        <span className="text-xs font-semibold text-green-400 bg-green-500/10 px-2 py-0.5 rounded animate-pulse">
                            Live Evaluation Connected
                        </span>
                    </div>

                    {occurrences.length === 0 ? (
                        <div className="py-8 text-center text-slate-500 italic text-sm">
                            Waiting for condition matches. No alerts triggered yet.
                        </div>
                    ) : (
                        <div className="space-y-2 max-h-[400px] overflow-y-auto pr-1">
                            {occurrences.map((occ) => {
                                const isSelected = selectedOccurrence?.id === occ.id;
                                return (
                                    <div
                                        key={occ.id}
                                        onClick={() => setSelectedOccurrence(occ)}
                                        className={`p-3 rounded border transition cursor-pointer ${isSelected
                                                ? 'bg-slate-850 border-indigo-500'
                                                : 'bg-slate-950 border-slate-850 hover:border-slate-750'
                                            }`}
                                    >
                                        <div className="flex justify-between items-start">
                                            <div className="space-y-1">
                                                <div className="flex items-center space-x-2">
                                                    <span className={`text-[10px] font-bold px-1.5 py-0.5 rounded ${getPriorityStyle(occ.evaluation_result.priority)}`}>
                                                        {occ.evaluation_result.priority}
                                                    </span>
                                                    <span className="text-xs font-bold text-slate-200">
                                                        {occ.evaluation_result.instruments.join(', ')} ({occ.evaluation_result.timeframes.join(', ')})
                                                    </span>
                                                </div>
                                                <code className="text-xs text-slate-400 block font-mono">
                                                    {occ.evaluation_result.triggered_conditions[0] || 'Condition Matched'}
                                                </code>
                                                <div className="text-[10px] text-slate-500 flex space-x-3">
                                                    <span>Confidence: {(occ.evaluation_result.confidence * 100).toFixed(0)}%</span>
                                                    <span>•</span>
                                                    <span>{new Date(occ.triggered_at * 1000).toLocaleTimeString()}</span>
                                                </div>
                                            </div>
                                            <div className="flex items-center space-x-2">
                                                <span className={`text-xs font-semibold uppercase tracking-wider ${getStatusColor(occ.status)}`}>
                                                    {occ.status}
                                                </span>

                                                {occ.status === 'TRIGGERED' && (
                                                    <div className="flex space-x-1" onClick={(e) => e.stopPropagation()}>
                                                        <button
                                                            onClick={() => onAcknowledge(occ.id)}
                                                            className="bg-indigo-600 hover:bg-indigo-500 text-white font-bold text-[10px] uppercase py-1 px-2 rounded transition"
                                                        >
                                                            Ack
                                                        </button>
                                                        <button
                                                            onClick={() => onSnooze(occ.id, 60)}
                                                            className="bg-slate-800 hover:bg-slate-700 text-slate-350 font-bold text-[10px] uppercase py-1 px-2 rounded transition"
                                                        >
                                                            Snooze
                                                        </button>
                                                    </div>
                                                )}
                                            </div>
                                        </div>
                                    </div>
                                );
                            })}
                        </div>
                    )}
                </div>

                {/* Explainability / Detail Pane */}
                {selectedOccurrence && (
                    <div className="bg-slate-900 border border-slate-800 rounded-lg p-5 shadow-lg space-y-4">
                        <div className="flex justify-between items-center pb-2 border-b border-slate-800">
                            <h3 className="text-md font-semibold text-white">Alert Detail & Explainability</h3>
                            <button
                                onClick={() => setSelectedOccurrence(null)}
                                className="text-slate-400 hover:text-slate-200 text-xs"
                            >
                                Close Details
                            </button>
                        </div>

                        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                            <div className="space-y-2">
                                <span className="block text-[10px] font-semibold text-slate-400 uppercase tracking-widest">
                                    Rule Trigger Condition
                                </span>
                                <code className="block bg-slate-950 p-2 border border-slate-850 rounded text-xs text-green-400 font-mono">
                                    {selectedOccurrence.evaluation_result.triggered_conditions.join(' AND ')}
                                </code>

                                <span className="block text-[10px] font-semibold text-slate-400 uppercase tracking-widest pt-2">
                                    Source Modules & Greeks
                                </span>
                                <div className="flex flex-wrap gap-1 text-[10px] font-mono text-slate-300 font-semibold">
                                    <span className="bg-slate-950 px-2 py-1 border border-slate-850 rounded">TECHNICAL ANALYSIS</span>
                                    <span className="bg-slate-950 px-2 py-1 border border-slate-850 rounded">MARKET STRUCTURE</span>
                                    <span className="bg-slate-950 px-2 py-1 border border-slate-850 rounded">OPTIONS GREEKS</span>
                                </div>
                            </div>

                            <div className="space-y-3">
                                <div>
                                    <span className="block text-[10px] font-semibold text-slate-400 uppercase tracking-widest mb-1">
                                        Supporting Evidence
                                    </span>
                                    <div className="bg-slate-950 p-2 rounded border border-slate-850 space-y-1">
                                        {Object.entries(selectedOccurrence.evaluation_result.supporting_evidence).map(([key, val]) => (
                                            <div key={key} className="flex justify-between text-xs font-mono">
                                                <span className="text-slate-400">{key}:</span>
                                                <span className="text-green-400">{typeof val === 'number' ? val.toFixed(2) : String(val)}</span>
                                            </div>
                                        ))}
                                        {Object.keys(selectedOccurrence.evaluation_result.supporting_evidence).length === 0 && (
                                            <span className="text-xs text-slate-500 italic">No details parsed</span>
                                        )}
                                    </div>
                                </div>

                                <div>
                                    <span className="block text-[10px] font-semibold text-slate-400 uppercase tracking-widest mb-1">
                                        Conflicting Evidence
                                    </span>
                                    <div className="bg-slate-950 p-2 rounded border border-slate-850 space-y-1">
                                        {Object.entries(selectedOccurrence.evaluation_result.conflicting_evidence).map(([key, val]) => (
                                            <div key={key} className="flex justify-between text-xs font-mono">
                                                <span className="text-slate-400">{key}:</span>
                                                <span className="text-red-400">{typeof val === 'number' ? val.toFixed(2) : String(val)}</span>
                                            </div>
                                        ))}
                                        {Object.keys(selectedOccurrence.evaluation_result.conflicting_evidence).length === 0 && (
                                            <span className="text-xs text-slate-500 italic">None detected</span>
                                        )}
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                )}
            </div>

        </div>
    );
}
