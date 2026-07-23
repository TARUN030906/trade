"use client";

import React, { useState } from "react";
import { Play, Sparkles, Plus, Trash2, ArrowRight } from "lucide-react";

interface WorkflowBuilderProps {
    onWorkflowDefined: (wf: any) => void;
}

export function WorkflowBuilder({ onWorkflowDefined }: WorkflowBuilderProps) {
    const [name, setName] = useState("Alert Volatility Action Trigger");
    const [triggerType, setTriggerType] = useState("MARKET_DATA");
    const [prompt, setPrompt] = useState("");
    const [aiLoading, setAiLoading] = useState(false);
    const [steps, setSteps] = useState<any[]>([
        { name: "Execute Margins Check", action: "EXECUTE_RISK_CHECK", conditions: [] },
        { name: "Post Slack Alert", action: "SEND_NOTIFICATION", conditions: [{ "field": "margin_level", "operator": "lt", "value": 1.5 }] }
    ]);

    const handleAddStep = () => {
        setSteps([...steps, { name: "Execute Strategy Run", action: "RUN_STRATEGY", conditions: [] }]);
    };

    const handleRemoveStep = (index: number) => {
        setSteps(steps.filter((_, i) => i !== index));
    };

    const handleUpdateStep = (index: number, key: string, val: any) => {
        const next = [...steps];
        next[index][key] = val;
        setSteps(next);
    };

    const handleGenerateAI = async () => {
        if (!prompt.trim()) return;
        setAiLoading(true);
        try {
            const res = await fetch("/api/workflow/ai/suggest", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ prompt })
            });
            if (res.ok) {
                const data = await res.json();
                setName(data.natural_summary.substring(0, 40));
                setSteps(data.steps);
            }
        } catch (e) {
            console.error(e);
        } finally {
            setAiLoading(false);
        }
    };

    const handleSave = () => {
        onWorkflowDefined({
            name,
            trigger_type: triggerType,
            steps
        });
    };

    return (
        <div className="rounded-2xl border border-zinc-900 bg-zinc-950/20 p-6 backdrop-blur-md space-y-5">

            {/* Title */}
            <div className="border-b border-zinc-900 pb-4 flex justify-between items-center">
                <div>
                    <h3 className="text-xs font-bold text-teal-400 uppercase tracking-widest">
                        Visual Workflow Orchestration Builder
                    </h3>
                    <p className="text-[10px] text-zinc-550 mt-1">
                        Build custom automated flows combining market event signals, limits audits, and strategy execution gates.
                    </p>
                </div>
            </div>

            {/* AI Suggest Section */}
            <div className="bg-emerald-950/10 border border-emerald-500/10 p-4 rounded-xl space-y-2">
                <label className="text-[9px] font-bold text-emerald-400 uppercase tracking-wider block">
                    AI Suggestion Flow (Interpretation Prompt)
                </label>
                <div className="flex gap-2">
                    <input
                        type="text"
                        className="flex-1 bg-zinc-900 border border-zinc-800 rounded-lg px-3 py-1.5 text-xs text-zinc-300 placeholder-zinc-650 font-mono focus:border-emerald-500 outline-none"
                        placeholder="e.g. If portfolio allocation exceeds 20%, trigger risk audit, then email managers."
                        value={prompt}
                        onChange={(e) => setPrompt(e.target.value)}
                    />
                    <button
                        onClick={handleGenerateAI}
                        disabled={aiLoading}
                        className="bg-emerald-500 hover:bg-emerald-600 font-bold px-3 py-1.5 rounded-lg text-zinc-950 text-[10px] flex items-center gap-1.5 shrink-0 transition-all"
                    >
                        <Sparkles className="h-3 w-3" />
                        <span>{aiLoading ? "Generating..." : "Auto-Flow"}</span>
                    </button>
                </div>
            </div>

            {/* Config Form field info */}
            <div className="grid grid-cols-2 gap-4">
                <div>
                    <label className="text-[9px] font-bold text-zinc-500 uppercase tracking-wider block mb-1">Workflow Title</label>
                    <input
                        type="text"
                        value={name}
                        onChange={(e) => setName(e.target.value)}
                        className="w-full bg-zinc-900 border border-zinc-800 rounded-lg px-3 py-1.5 text-xs text-zinc-200 font-mono outline-none focus:border-teal-500"
                    />
                </div>

                <div>
                    <label className="text-[9px] font-bold text-zinc-500 uppercase tracking-wider block mb-1">Trigger Domain Event</label>
                    <select
                        value={triggerType}
                        onChange={(e) => setTriggerType(e.target.value)}
                        className="w-full bg-zinc-900 border border-zinc-800 rounded-lg px-3 py-1.5 text-xs text-zinc-200 outline-none focus:border-teal-500"
                    >
                        <option value="MARKET_DATA">MARKET_DATA (Exchange Tick, Price Drift)</option>
                        <option value="ALERTS">ALERTS (Indicators alerts)</option>
                        <option value="ECONOMIC_EVENTS">ECONOMIC_EVENTS (Inflation rates, GDP releases)</option>
                        <option value="ML_PREDICTIONS">ML_PREDICTIONS (Trend changes alerts)</option>
                        <option value="MANUAL">MANUAL (One-click execute triggers)</option>
                    </select>
                </div>
            </div>

            {/* Steps List */}
            <div className="space-y-3">
                <div className="flex justify-between items-center">
                    <label className="text-[9px] font-bold text-zinc-400 uppercase tracking-wider">Sequential Executive Pipeline</label>
                    <button
                        onClick={handleAddStep}
                        className="text-[9px] font-bold text-teal-400 flex items-center gap-1 hover:text-teal-500"
                    >
                        <Plus className="h-3 w-3" />
                        <span>Add Action Step</span>
                    </button>
                </div>

                {steps.map((st, idx) => (
                    <div key={idx} className="bg-zinc-900/40 border border-zinc-900 p-4 rounded-xl space-y-3 relative group">
                        <button
                            onClick={() => handleRemoveStep(idx)}
                            className="absolute top-4 right-4 text-zinc-650 hover:text-rose-500"
                        >
                            <Trash2 className="h-3.5 w-3.5" />
                        </button>

                        <div className="grid grid-cols-2 gap-3 pr-8">
                            <div>
                                <label className="text-[8px] text-zinc-550 block mb-0.5">Step Name</label>
                                <input
                                    type="text"
                                    value={st.name}
                                    onChange={(e) => handleUpdateStep(idx, "name", e.target.value)}
                                    className="w-full bg-zinc-950 border border-zinc-850 rounded px-2.5 py-1 text-[11px] text-zinc-200 outline-none"
                                />
                            </div>

                            <div>
                                <label className="text-[8px] text-zinc-550 block mb-0.5">Action Executable</label>
                                <select
                                    value={st.action}
                                    onChange={(e) => handleUpdateStep(idx, "action", e.target.value)}
                                    className="w-full bg-zinc-950 border border-zinc-850 rounded px-2 py-1 text-[11px] text-zinc-200 outline-none"
                                >
                                    <option value="EXECUTE_RISK_CHECK">Risk Audit check</option>
                                    <option value="SEND_NOTIFICATION">Channel Notification</option>
                                    <option value="RUN_STRATEGY">Execute Trade Strategy</option>
                                    <option value="START_BACKTEST">Trigger Backtest run</option>
                                    <option value="GENERATE_REPORT">Generate PDF Ledger</option>
                                    <option value="CALL_EXTERNAL_API">Outbound API Webhook</option>
                                </select>
                            </div>
                        </div>
                    </div>
                ))}
            </div>

            {/* Save Button */}
            <button
                onClick={handleSave}
                className="w-full bg-teal-500 hover:bg-teal-650 text-zinc-950 font-bold py-2 rounded-lg text-xs transition-all flex items-center justify-center gap-1.5"
            >
                <Play className="h-3.5 w-3.5" />
                <span>Deploy & Publish Automation</span>
            </button>

        </div>
    );
}
