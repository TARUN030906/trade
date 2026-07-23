"use client";

import React from "react";
import { ArrowRight, Settings, Plus, Zap, AlertTriangle, ShieldCheck } from "lucide-react";

interface FlowStep {
    name: string;
    action: string;
    conditions?: any[];
}

interface VisualFlowEditorProps {
    name: string;
    triggerType: string;
    steps: FlowStep[];
}

export function VisualFlowEditor({ name, triggerType, steps }: VisualFlowEditorProps) {
    return (
        <div className="rounded-2xl border border-zinc-900 bg-zinc-950/20 p-6 backdrop-blur-md">

            {/* Title */}
            <div className="border-b border-zinc-900 pb-3 mb-5">
                <h3 className="text-xs font-bold text-teal-400 uppercase tracking-widest flex items-center gap-1.5">
                    <Settings className="h-4 w-4 text-teal-400" />
                    <span>Active Flow Diagram Canvas</span>
                </h3>
                <p className="text-[10px] text-zinc-550 mt-1">
                    Visual chart representing execution pipelines for: {name || "Draft Flow"}.
                </p>
            </div>

            {/* Diagram nodes */}
            <div className="flex flex-col md:flex-row items-center justify-start gap-4 overflow-x-auto py-6">

                {/* Node 1: Trigger Event */}
                <div className="bg-teal-500/10 border border-teal-500/30 p-4 rounded-xl text-center min-w-[140px] relative">
                    <Zap className="h-4 w-4 text-teal-400 mx-auto mb-1.5" />
                    <span className="block text-[8px] text-zinc-500 font-bold uppercase tracking-wider">TRIGGER</span>
                    <span className="block text-[10px] text-zinc-200 font-bold font-mono mt-0.5">{triggerType}</span>
                </div>

                <ArrowRight className="h-4 w-4 text-zinc-700 shrink-0 hidden md:block" />

                {/* Action nodes looping */}
                {steps.map((st, idx) => (
                    <React.Fragment key={idx}>
                        <div className="bg-zinc-900 border border-zinc-800 p-4 rounded-xl min-w-[150px] relative max-w-[200px] text-center">
                            {st.conditions && st.conditions.length > 0 && (
                                <span className="absolute -top-2.5 left-1/2 -translate-x-1/2 bg-purple-950 border border-purple-550/40 text-purple-400 text-[7px] font-black px-1.5 py-0.5 rounded-full font-mono uppercase tracking-wider scale-90">
                                    Cond Match
                                </span>
                            )}

                            <span className="block text-[8px] text-zinc-550 font-bold uppercase tracking-wider">STEP {idx + 1}</span>
                            <span className="block text-[11px] text-zinc-100 font-bold mt-1 leading-tight">{st.name}</span>

                            <span className="block text-[9px] text-teal-420 text-teal-400 font-mono mt-1 px-1.5 py-0.5 bg-zinc-950/60 rounded border border-zinc-850 truncate">
                                {st.action.replace(/_/g, " ")}
                            </span>
                        </div>

                        {idx < steps.length - 1 && (
                            <ArrowRight className="h-4 w-4 text-zinc-700 shrink-0 hidden md:block" />
                        )}
                    </React.Fragment>
                ))}

                {steps.length === 0 && (
                    <div className="text-zinc-650 font-mono text-[10px] py-4">
                        No pipeline steps configured. Add actions.
                    </div>
                )}
            </div>

        </div>
    );
}
