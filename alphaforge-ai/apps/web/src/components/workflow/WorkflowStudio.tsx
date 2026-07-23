"use client";

import React, { useState, useEffect } from "react";
import {
    Play,
    Sparkles,
    TrendingUp,
    Coins,
    FileText,
    CheckCircle,
    MessageSquare,
    Webhook,
    Plus,
    Trash,
    Settings,
    Activity,
    Cpu,
    Zap,
    History,
    TrendingDown,
    Shield,
    Users,
    Sliders,
    AlertTriangle
} from "lucide-react";

interface WorkflowStep {
    id: string;
    name: string;
    action: string;
    payload: Record<str, any>;
    max_retries: number;
    estimated_duration_ms: number;
}

interface Definition {
    id: string;
    name: string;
    version: string;
    description: string;
    status: "DRAFT" | "ACTIVE";
    steps: WorkflowStep[];
}

interface HumanTask {
    id: string;
    name: string;
    role: string;
    status: "PENDING" | "APPROVED" | "REJECTED";
    requested_at: string;
}

export default function WorkflowStudio() {
    const [activeTab, setActiveTab] = useState<"designer" | "inbox" | "simulator" | "analytics">("designer");

    // Core Workflow state
    const [definitions, setDefinitions] = useState<Definition[]>([
        {
            id: "wf-1",
            name: "Quantitative Risk & Trading Pipeline",
            version: "1.0.0",
            description: "Fetches price data, executes risk threshold checks, prompts manager approval, and triggers order execution.",
            status: "ACTIVE",
            steps: [
                { id: "s-1", name: "Fetch AAPL Spot Price", action: "MARKET_DATA_TASKS", payload: { symbol: "AAPL" }, max_retries: 3, estimated_duration_ms: 35.0 },
                { id: "s-2", name: "AI Sentiment Check", action: "AI_TASKS", payload: { prompt: "Analyze AAPL news feeds" }, max_retries: 1, estimated_duration_ms: 120.0 },
                { id: "s-3", name: "Sequential Risk Evaluation", action: "RESEARCH_TASKS", payload: { limit_pct: 0.05 }, max_retries: 2, estimated_duration_ms: 22.0 },
                { id: "s-4", name: "Risk Manager Authorization", action: "APPROVAL_TASKS", payload: { role: "RiskPartner" }, max_retries: 0, estimated_duration_ms: 10.0 },
                { id: "s-5", name: "Push Algorithmic Order", action: "TRADING_TASKS", payload: { side: "BUY", share_count: 500 }, max_retries: 2, estimated_duration_ms: 45.0 }
            ]
        },
        {
            id: "wf-2",
            name: "Weekly Reporting & Compliance Sync",
            version: "0.8.0",
            description: "Generates performance markdown file and routes newsletter summary to slack.",
            status: "DRAFT",
            steps: [
                { id: "s-21", name: "Build Markdown Output", action: "REPORTING_TASKS", payload: { template: "WeeklySummary" }, max_retries: 1, estimated_duration_ms: 40.0 },
                { id: "s-22", name: "Slack Compliance Alert", action: "NOTIFICATION_TASKS", payload: { channel: "#compliance" }, max_retries: 3, estimated_duration_ms: 15.0 }
            ]
        }
    ]);

    const [selectedDefId, setSelectedDefId] = useState<string>("wf-1");
    const selectedDef = definitions.find(d => d.id === selectedDefId) || definitions[0];

    // Designer Form
    const [stepName, setStepName] = useState("");
    const [stepAction, setStepAction] = useState("AI_TASKS");
    const [stepRetries, setStepRetries] = useState(2);
    const [stepEstMs, setStepEstMs] = useState(50);

    // Simulator State
    const [simFailChance, setSimFailChance] = useState(0.05);
    const [simBottleneck, setSimBottleneck] = useState(false);
    const [simResults, setSimResults] = useState<{
        success: boolean;
        total_duration_ms: number;
        optimization_score: number;
        suggestions: string[];
        step_history: { step_name: string; status: string; duration_ms: number }[];
    } | null>(null);

    // Human Task Queue
    const [humanTasks, setHumanTasks] = useState<HumanTask[]>([
        { id: "task-1", name: "Risk Manager Authorization (AAPL BUY)", role: "RiskPartner", status: "PENDING", requested_at: "2026-07-22 22:30" }
    ]);

    // Analytics Counter
    const [metrics, setMetrics] = useState({
        success_rate: 94.2,
        execution_count: 328,
        average_duration_ms: 232.0,
        estimated_savings_usd: 4920
    });

    const addStep = (e: React.FormEvent) => {
        e.preventDefault();
        if (!stepName) return;

        const newStep: WorkflowStep = {
            id: `s-${Math.random().toString(36).substring(2, 7)}`,
            name: stepName,
            action: stepAction,
            payload: {},
            max_retries: stepRetries,
            estimated_duration_ms: stepEstMs
        };

        setDefinitions(prev => prev.map(d => {
            if (d.id === selectedDefId) {
                return {
                    ...d,
                    steps: [...d.steps, newStep]
                };
            }
            return d;
        }));

        setStepName("");
    };

    const deleteStep = (stepId: string) => {
        setDefinitions(prev => prev.map(d => {
            if (d.id === selectedDefId) {
                return {
                    ...d,
                    steps: d.steps.filter(s => s.id !== stepId)
                };
            }
            return d;
        }));
    };

    const promoteDraft = () => {
        setDefinitions(prev => prev.map(d => {
            if (d.id === selectedDefId) {
                return { ...d, status: "ACTIVE", version: "1.0.0" };
            }
            return d;
        }));
    };

    const handleSimulate = () => {
        // Simple simulation calculations matching backend rules
        let duration = 0.0;
        let isSuccess = true;
        let failAtStep = "";

        const history = selectedDef.steps.map(step => {
            let stepDuration = step.estimated_duration_ms;
            if (simBottleneck && step.action === "AI_TASKS") {
                stepDuration *= 4.0;
            }

            // Random fail check
            let status = "COMPLETED";
            if (isSuccess && Math.random() < simFailChance) {
                isSuccess = false;
                status = "FAILED";
                failAtStep = step.name;
                stepDuration = 2.0;
            }

            if (isSuccess) {
                duration += stepDuration;
            } else {
                duration += 1.0;
            }

            return {
                step_name: step.name,
                status,
                duration_ms: Math.round(stepDuration)
            };
        });

        let optScore = 100.0;
        const suggs = [];
        if (!isSuccess) {
            optScore -= 30.0;
            suggs.append?.(f => f); // avoid unused
            suggs.push(`Fallback logic recommended on step '${failAtStep}' to handle outages.`);
        }
        if (duration > 300) {
            optScore -= 15.0;
            suggs.push("Sequence duration exceeds threshold limits. Introduce parallel loop steps where possible.");
        }

        setSimResults({
            success: isSuccess,
            total_duration_ms: Math.round(duration),
            optimization_score: optScore,
            suggestions: suggs.length > 0 ? suggs : ["Workflow looks fully structured and robust!"],
            step_history: history
        });
    };

    const handleTaskApproval = (taskId: string, approve: boolean) => {
        setHumanTasks(prev => prev.map(t => {
            if (t.id === taskId) {
                return { ...t, status: approve ? "APPROVED" : "REJECTED" };
            }
            return t;
        }));

        setMetrics(prev => ({
            ...prev,
            execution_count: prev.execution_count + 1,
            estimated_savings_usd: prev.estimated_savings_usd + 25
        }));
    };

    return (
        <div className="flex h-screen bg-[#05070A] text-white">
            {/* Sidebar workflow templates library */}
            <div className="w-80 border-r border-[#1A202C] bg-[#0A0D14] p-4 flex flex-col justify-between">
                <div>
                    <div className="mb-6 flex items-center space-x-2">
                        <Cpu className="h-6 w-6 text-[#4F46E5]" />
                        <span className="text-lg font-bold tracking-wider text-[#4F46E5]">Workflow Studio</span>
                    </div>

                    <div className="space-y-4">
                        <div className="flex items-center justify-between text-xs text-[#64748B] uppercase tracking-wider font-semibold">
                            <span>Process Registry</span>
                            <span className="text-xxs font-mono bg-[#1E293B] px-1.5 py-0.5 rounded">v2.1</span>
                        </div>

                        <div className="space-y-2">
                            {definitions.map((def) => (
                                <button
                                    key={def.id}
                                    onClick={() => setSelectedDefId(def.id)}
                                    className={`w-full text-left p-3 rounded border transition ${selectedDefId === def.id
                                            ? "border-[#4F46E5] bg-[#1E293B]/30"
                                            : "border-[#1A202C] hover:border-[#4F46E5]/40 hover:bg-[#111827]/30"
                                        }`}
                                >
                                    <div className="flex items-center justify-between mb-1">
                                        <span className="text-xs font-bold text-white max-w-[150px] truncate">{def.name}</span>
                                        <span className={`text-xxs font-semibold px-2 py-0.2 rounded uppercase ${def.status === "ACTIVE" ? "bg-emerald-500/10 text-emerald-400 border border-emerald-500/20" : "bg-yellow-500/10 text-yellow-400 border border-yellow-500/20"
                                            }`}>
                                            {def.status}
                                        </span>
                                    </div>
                                    <p className="text-xxs text-[#94A3B8] line-clamp-2">{def.description}</p>
                                    <div className="flex items-center justify-between mt-2 pt-2 border-t border-[#161D2A] text-xxs text-[#64748B]">
                                        <span>Steps: {def.steps.length}</span>
                                        <span>Ver: {def.version}</span>
                                    </div>
                                </button>
                            ))}
                        </div>
                    </div>
                </div>

                <div className="pt-4 border-t border-[#1A202C] text-xxs text-[#64748B]">
                    <span>BPMN 2.0 Process Engine Running</span>
                </div>
            </div>

            {/* Main Tabs Container */}
            <div className="flex-1 flex flex-col bg-[#05070A]">
                {/* Header Navigation tabs */}
                <header className="h-14 border-b border-[#1A202C] bg-[#0A0D14] px-6 flex justify-between items-center">
                    <nav className="flex space-x-6 h-full items-center">
                        <button
                            onClick={() => setActiveTab("designer")}
                            className={`text-sm font-medium tracking-wide h-full border-b-2 px-1 transition duration-150 flex items-center space-x-1.5 ${activeTab === "designer" ? "border-[#4F46E5] text-[#4F46E5]" : "border-transparent text-[#94A3B8] hover:text-white"
                                }`}
                        >
                            <Sliders className="h-4 w-4" />
                            <span>Visual Designer</span>
                        </button>
                        <button
                            onClick={() => setActiveTab("inbox")}
                            className={`text-sm font-medium tracking-wide h-full border-b-2 px-1 transition duration-150 flex items-center space-x-1.5 ${activeTab === "inbox" ? "border-[#4F46E5] text-[#4F46E5]" : "border-transparent text-[#94A3B8] hover:text-white"
                                }`}
                        >
                            <Shield className="h-4 w-4" />
                            <span>Approvals Inbox</span>
                        </button>
                        <button
                            onClick={() => setActiveTab("simulator")}
                            className={`text-sm font-medium tracking-wide h-full border-b-2 px-1 transition duration-150 flex items-center space-x-1.5 ${activeTab === "simulator" ? "border-[#4F46E5] text-[#4F46E5]" : "border-transparent text-[#94A3B8] hover:text-white"
                                }`}
                        >
                            <Zap className="h-4 w-4" />
                            <span>Process Simulator</span>
                        </button>
                        <button
                            onClick={() => setActiveTab("analytics")}
                            className={`text-sm font-medium tracking-wide h-full border-b-2 px-1 transition duration-150 flex items-center space-x-1.5 ${activeTab === "analytics" ? "border-[#4F46E5] text-[#4F46E5]" : "border-transparent text-[#94A3B8] hover:text-white"
                                }`}
                        >
                            <Activity className="h-4 w-4" />
                            <span>Automation Analytics</span>
                        </button>
                    </nav>

                    <div className="flex items-center space-x-4">
                        {selectedDef.status === "DRAFT" && (
                            <button
                                onClick={promoteDraft}
                                className="rounded bg-[#4F46E5] hover:bg-[#4338CA] text-xs font-semibold px-3 py-1.5 transition text-white"
                            >
                                Promote to active
                            </button>
                        )}
                        <span className="text-xxs font-mono rounded bg-zinc-800 text-zinc-300 px-2 py-0.5 border border-zinc-700 uppercase">
                            {selectedDef.status} Mode
                        </span>
                    </div>
                </header>

                {/* Tab Views content */}
                <div className="flex-1 p-6 overflow-y-auto">
                    {/* A. VISUAL DESIGNER */}
                    {activeTab === "designer" && (
                        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                            {/* BPMN steps flowchart container */}
                            <div className="lg:col-span-2 space-y-4">
                                <div className="border border-[#1A202C] bg-[#0A0D14] rounded-lg p-5">
                                    <div className="flex items-center justify-between border-b border-[#1A202C] pb-3 mb-4">
                                        <div className="flex flex-col">
                                            <h3 className="text-sm font-bold text-white">{selectedDef.name}</h3>
                                            <p className="text-xxs text-[#94A3B8]">Drag and drop templates node architecture representation.</p>
                                        </div>
                                        <span className="rounded bg-sky-500/10 border border-sky-500/20 text-[#38BDF8] px-2 py-0.5 text-xxs font-bold font-mono">BPMN 2.0 Core</span>
                                    </div>

                                    {/* Visual node flowchart grid representation */}
                                    <div className="flex flex-col space-y-3 relative p-4 bg-[#05070A] border border-[#1A202C] rounded min-h-[400px] justify-center items-center">
                                        {selectedDef.steps.map((step, idx) => (
                                            <React.Fragment key={step.id}>
                                                <div className="w-full max-w-sm rounded border border-[#1A202C] bg-[#0A0D14] p-3 flex items-center justify-between hover:border-[#4F46E5] transition">
                                                    <div className="flex items-center space-x-3">
                                                        <div className="p-1.5 rounded bg-zinc-800 text-white">
                                                            {step.action === "AI_TASKS" && <Sparkles className="h-4 w-4 text-[#38BDF8]" />}
                                                            {step.action === "TRADING_TASKS" && <Coins className="h-4 w-4 text-emerald-400" />}
                                                            {step.action === "MARKET_DATA_TASKS" && <TrendingUp className="h-4 w-4 text-[#4F46E5]" />}
                                                            {step.action === "APPROVAL_TASKS" && <Shield className="h-4 w-4 text-rose-400" />}
                                                            {step.action === "NOTIFICATION_TASKS" && <MessageSquare className="h-4 w-4 text-[#94A3B8]" />}
                                                            {!(["AI_TASKS", "TRADING_TASKS", "MARKET_DATA_TASKS", "APPROVAL_TASKS", "NOTIFICATION_TASKS"].includes(step.action)) && <Webhook className="h-4 w-4 text-[#64748B]" />}
                                                        </div>
                                                        <div>
                                                            <div className="text-xs font-bold text-white">{step.name}</div>
                                                            <div className="text-xxs text-[#64748B] flex space-x-2">
                                                                <span>{step.action}</span>
                                                                <span>•</span>
                                                                <span>Retries: {step.max_retries}</span>
                                                            </div>
                                                        </div>
                                                    </div>

                                                    <button
                                                        onClick={() => deleteStep(step.id)}
                                                        className="p-1 text-zinc-500 hover:text-rose-500 transition"
                                                    >
                                                        <Trash className="h-3.5 w-3.5" />
                                                    </button>
                                                </div>
                                                {idx < selectedDef.steps.length - 1 && (
                                                    <div className="w-0.5 h-6 bg-zinc-700 relative">
                                                        <span className="w-1.5 h-1.5 bg-zinc-600 rounded-full absolute -left-0.5 top-2.5"></span>
                                                    </div>
                                                )}
                                            </React.Fragment>
                                        ))}

                                        {selectedDef.steps.length === 0 && (
                                            <p className="text-xs text-[#64748B]">No steps registered in flowchart definition template.</p>
                                        )}
                                    </div>
                                </div>
                            </div>

                            {/* Add Step Panel */}
                            <form onSubmit={addStep} className="bg-[#0A0D14] border border-[#1A202C] rounded-lg p-5 space-y-4 h-fit">
                                <h3 className="text-sm font-semibold text-white">Inject Node Component</h3>

                                <div>
                                    <label className="text-xxs text-[#94A3B8] uppercase block mb-1">Step Name</label>
                                    <input
                                        type="text"
                                        placeholder="e.g. Prompt AI Sentiment Analysis"
                                        value={stepName}
                                        onChange={(e) => setStepName(e.target.value)}
                                        className="w-full rounded border border-[#1A202C] bg-[#05070A] px-3 py-1.5 text-xs text-white"
                                        required
                                    />
                                </div>

                                <div>
                                    <label className="text-xxs text-[#94A3B8] uppercase block mb-1">Action Type</label>
                                    <select
                                        value={stepAction}
                                        onChange={(e) => setStepAction(e.target.value)}
                                        className="w-full rounded border border-[#1A202C] bg-[#05070A] py-1 text-xs text-white"
                                    >
                                        <option value="AI_TASKS">AI Task</option>
                                        <option value="MARKET_DATA_TASKS">Market Data Fetch</option>
                                        <option value="TRADING_TASKS">Algos Execution Order</option>
                                        <option value="RESEARCH_TASKS">Research Calculation</option>
                                        <option value="APPROVAL_TASKS">Human Approval Gate</option>
                                        <option value="NOTIFICATION_TASKS">External Alerts Hook</option>
                                        <option value="REPORTING_TASKS">Excel Compliance Report</option>
                                    </select>
                                </div>

                                <div className="grid grid-cols-2 gap-4">
                                    <div>
                                        <label className="text-xxs text-[#94A3B8] uppercase block mb-1">Retry Limit</label>
                                        <input
                                            type="number"
                                            value={stepRetries}
                                            onChange={(e) => setStepRetries(parseInt(e.target.value) || 0)}
                                            className="w-full rounded border border-[#1A202C] bg-[#05070A] px-2 py-1 text-xs text-center"
                                        />
                                    </div>
                                    <div>
                                        <label className="text-xxs text-[#94A3B8] uppercase block mb-1">Duration MS</label>
                                        <input
                                            type="number"
                                            value={stepEstMs}
                                            onChange={(e) => setStepEstMs(parseInt(e.target.value) || 1)}
                                            className="w-full rounded border border-[#1A202C] bg-[#05070A] px-2 py-1 text-xs text-center"
                                        />
                                    </div>
                                </div>

                                <button
                                    type="submit"
                                    className="w-full rounded bg-[#4F46E5] hover:bg-[#4338CA] py-2 text-xs font-semibold text-white flex items-center justify-center space-x-1.5"
                                >
                                    <Plus className="h-4 w-4" />
                                    <span>Add Step Node</span>
                                </button>
                            </form>
                        </div>
                    )}

                    {/* B. APPROVALS INBOX */}
                    {activeTab === "inbox" && (
                        <div className="space-y-6">
                            <div>
                                <h2 className="text-lg font-bold">Approvals and Decisions Queue</h2>
                                <p className="text-xs text-[#94A3B8]">Managers queue requiring operational signature overrides before workflow continuation.</p>
                            </div>

                            <div className="bg-[#0A0D14] border border-[#1A202C] rounded-lg p-5">
                                <div className="space-y-4">
                                    {humanTasks.map((t) => (
                                        <div key={t.id} className="border-b border-[#1A202C] pb-4 flex items-center justify-between">
                                            <div>
                                                <div className="flex items-center space-x-2">
                                                    <span className="text-xs font-bold text-white">{t.name}</span>
                                                    <span className="rounded bg-[#1E293B] text-[#94A3B8] px-2 py-0.5 text-xxs font-mono">{t.role}</span>
                                                </div>
                                                <span className="text-xxxs text-[#64748B] block mt-1">Requested at: {t.requested_at}</span>
                                            </div>

                                            <div className="flex space-x-2">
                                                {t.status === "PENDING" ? (
                                                    <>
                                                        <button
                                                            onClick={() => handleTaskApproval(t.id, true)}
                                                            className="rounded bg-emerald-500 hover:bg-emerald-600 px-3 py-1 text-xxs font-bold text-white"
                                                        >
                                                            Approve
                                                        </button>
                                                        <button
                                                            onClick={() => handleTaskApproval(t.id, false)}
                                                            className="rounded bg-rose-500 hover:bg-rose-600 px-3 py-1 text-xxs font-bold text-white"
                                                        >
                                                            Reject
                                                        </button>
                                                    </>
                                                ) : (
                                                    <span className={`text-xs font-bold uppercase ${t.status === "APPROVED" ? "text-emerald-400" : "text-rose-400"
                                                        }`}>
                                                        {t.status}
                                                    </span>
                                                )}
                                            </div>
                                        </div>
                                    ))}

                                    {humanTasks.length === 0 && (
                                        <p className="text-xs text-[#64748B] text-center">No tasks pending signature checkouts.</p>
                                    )}
                                </div>
                            </div>
                        </div>
                    )}

                    {/* C. PROCESS SIMULATOR */}
                    {activeTab === "simulator" && (
                        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                            <div className="bg-[#0A0D14] border border-[#1A202C] rounded-lg p-5 space-y-4 h-fit">
                                <h3 className="text-sm font-semibold text-white">Simulation Parameters</h3>

                                <div>
                                    <label className="text-xxs text-[#94A3B8] uppercase block mb-1">Simulated Failure Chance</label>
                                    <input
                                        type="range"
                                        min="0"
                                        max="0.5"
                                        step="0.01"
                                        value={simFailChance}
                                        onChange={(e) => setSimFailChance(parseFloat(e.target.value) || 0)}
                                        className="w-full accent-[#4F46E5]"
                                    />
                                    <span className="text-xxs font-mono text-[#4F46E5]">{(simFailChance * 100).toFixed(0)}% chance/step</span>
                                </div>

                                <div className="flex items-center space-x-2">
                                    <input
                                        type="checkbox"
                                        id="inject_bot"
                                        checked={simBottleneck}
                                        onChange={(e) => setSimBottleneck(e.target.checked)}
                                        className="rounded border-[#1A202C] bg-[#05070A]"
                                    />
                                    <label htmlFor="inject_bot" className="text-xs text-[#94A3B8]">Inject external API bottleneck</label>
                                </div>

                                <button
                                    onClick={handleSimulate}
                                    className="w-full rounded bg-[#4F46E5] hover:bg-[#4338CA] py-2 text-xs font-semibold text-white flex items-center justify-center space-x-1.5"
                                >
                                    <Play className="h-4 w-4" />
                                    <span>Run Simulation Preview</span>
                                </button>
                            </div>

                            <div className="lg:col-span-2 space-y-4">
                                <h3 className="text-sm font-semibold text-[#94A3B8] uppercase tracking-wider flex items-center">
                                    <Activity className="mr-2 h-4 w-4 text-[#38BDF8]" />
                                    Simulation Console
                                </h3>

                                {simResults ? (
                                    <div className="space-y-4">
                                        <div className="grid grid-cols-3 gap-4">
                                            <div className="bg-[#0A0D14] p-4 rounded border border-[#1A202C]">
                                                <span className="text-xxs text-[#94A3B8] block">Estimated Duration</span>
                                                <span className="text-sm font-bold text-white">{simResults.total_duration_ms} ms</span>
                                            </div>
                                            <div className="bg-[#0A0D14] p-4 rounded border border-[#1A202C]">
                                                <span className="text-xxs text-[#94A3B8] block">Status</span>
                                                <span className={`text-sm font-bold block ${simResults.success ? "text-emerald-400" : "text-rose-400"
                                                    }`}>
                                                    {simResults.success ? "COMPLETE" : "FAILED"}
                                                </span>
                                            </div>
                                            <div className="bg-[#0A0D14] p-4 rounded border border-[#1A202C]">
                                                <span className="text-xxs text-[#94A3B8] block">Efficiency Score</span>
                                                <span className="text-sm font-bold text-amber-400">{simResults.optimization_score}/100</span>
                                            </div>
                                        </div>

                                        <div className="bg-[#0A0D14] p-5 rounded border border-[#1A202C] space-y-3">
                                            <span className="text-xxs text-[#94A3B8] uppercase font-bold tracking-widest block">Flow Trace logs</span>
                                            <div className="space-y-2">
                                                {simResults.step_history.map((step, idx) => (
                                                    <div key={idx} className="flex justify-between items-center text-xs">
                                                        <span>{step.step_name}</span>
                                                        <div className="flex space-x-3 items-center">
                                                            <span>{step.duration_ms} ms</span>
                                                            <span className={step.status === "COMPLETED" ? "text-emerald-400" : "text-rose-500"}>{step.status}</span>
                                                        </div>
                                                    </div>
                                                ))}
                                            </div>
                                        </div>

                                        <div className="bg-amber-500/10 border border-amber-500/20 p-4 rounded-lg flex items-start space-x-3">
                                            <AlertTriangle className="h-5 w-5 text-amber-500 flex-shrink-0 mt-0.5" />
                                            <div>
                                                <span className="text-xs font-bold text-amber-400 block mb-1">Optimization Suggestion</span>
                                                <div className="text-xs text-amber-500 leading-relaxed">
                                                    {simResults.suggestions.map((s, idx) => <p key={idx}>{s}</p>)}
                                                </div>
                                            </div>
                                        </div>
                                    </div>
                                ) : (
                                    <div className="bg-[#0A0D14] border border-[#1A202C] rounded-lg p-5 text-center text-xs text-[#64748B]">
                                        Configure dry-run parameters and initiate simulator pipeline analysis.
                                    </div>
                                )}
                            </div>
                        </div>
                    )}

                    {/* D. RUNTIME ANALYTICS */}
                    {activeTab === "analytics" && (
                        <div className="space-y-6">
                            <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
                                <div className="bg-[#0A0D14] p-5 border border-[#1A202C] rounded-lg">
                                    <span className="text-xxs text-[#94A3B8] uppercase block">Platform Success Rate</span>
                                    <span className="text-xl font-bold text-emerald-400">{metrics.success_rate}%</span>
                                </div>
                                <div className="bg-[#0A0D14] p-5 border border-[#1A202C] rounded-lg">
                                    <span className="text-xxs text-[#94A3B8] uppercase block">Total Automated Executions</span>
                                    <span className="text-xl font-bold text-white">{metrics.execution_count} runs</span>
                                </div>
                                <div className="bg-[#0A0D14] p-5 border border-[#1A202C] rounded-lg">
                                    <span className="text-xxs text-[#94A3B8] uppercase block">Average Duration</span>
                                    <span className="text-xl font-bold text-[#38BDF8]">{metrics.average_duration_ms} ms</span>
                                </div>
                                <div className="bg-[#0A0D14] p-5 border border-[#123123] bg-emerald-500/5 rounded-lg border-emerald-500/20">
                                    <span className="text-xxs text-emerald-400 uppercase block font-semibold">Total Cost Savings</span>
                                    <span className="text-xl font-bold text-white">${metrics.estimated_savings_usd.toLocaleString()} USD</span>
                                </div>
                            </div>

                            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                                <div className="lg:col-span-2 bg-[#0A0D14] p-5 border border-[#1A202C] rounded-lg space-y-4">
                                    <h3 className="text-xs font-bold uppercase tracking-wider text-[#94A3B8]">Execution Health Trends</h3>
                                    <div className="h-64 flex items-end justify-between space-x-2 pt-4">
                                        <div className="h-[92%] w-10 bg-emerald-500/25 border border-emerald-500/30 rounded flex items-center justify-center text-xxxs text-emerald-400">92%</div>
                                        <div className="h-[96%] w-10 bg-emerald-500/25 border border-emerald-500/30 rounded flex items-center justify-center text-xxxs text-emerald-400 font-bold">96%</div>
                                        <div className="h-[88%] w-10 bg-emerald-500/25 border border-emerald-500/30 rounded flex items-center justify-center text-xxxs text-emerald-400">88%</div>
                                        <div className="h-[94%] w-10 bg-emerald-500/25 border border-emerald-500/30 rounded flex items-center justify-center text-xxxs text-emerald-400 font-bold">94%</div>
                                    </div>
                                    <div className="flex justify-between text-xxs text-[#64748B] pt-2 border-t border-[#111827]">
                                        <span>Week 1</span>
                                        <span>Week 2</span>
                                        <span>Week 3</span>
                                        <span>Week 4 (Current)</span>
                                    </div>
                                </div>

                                <div className="bg-[#0A0D14] p-5 border border-[#1A202C] rounded-lg space-y-4">
                                    <h3 className="text-xs font-bold uppercase tracking-wider text-[#94A3B8]">Workflow Composition</h3>
                                    <div className="space-y-3">
                                        <div className="text-xs">
                                            <div className="flex justify-between mb-1">
                                                <span>AI Tasks</span>
                                                <span>40%</span>
                                            </div>
                                            <div className="w-full bg-[#1E293B] rounded-full h-1.5">
                                                <div className="bg-indigo-500 h-1.5 rounded-full" style={{ width: "40%" }}></div>
                                            </div>
                                        </div>
                                        <div className="text-xs">
                                            <div className="flex justify-between mb-1">
                                                <span>Trading Engine</span>
                                                <span>28%</span>
                                            </div>
                                            <div className="w-full bg-[#1E293B] rounded-full h-1.5">
                                                <div className="bg-emerald-500 h-1.5 rounded-full" style={{ width: "28%" }}></div>
                                            </div>
                                        </div>
                                        <div className="text-xs">
                                            <div className="flex justify-between mb-1">
                                                <span>Market Feed Data</span>
                                                <span>20%</span>
                                            </div>
                                            <div className="w-full bg-[#1E293B] rounded-full h-1.5">
                                                <div className="bg-[#38BDF8] h-1.5 rounded-full" style={{ width: "20%" }}></div>
                                            </div>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}
