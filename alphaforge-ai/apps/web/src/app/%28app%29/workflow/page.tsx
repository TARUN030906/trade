"use client";

import React, { useState, useEffect } from "react";
import { WorkflowBuilder } from "@/components/workflow/WorkflowBuilder";
import { VisualFlowEditor } from "@/components/workflow/VisualFlowEditor";
import { WorkflowMonitor } from "@/components/workflow/WorkflowMonitor";
import { ExecutionTimeline } from "@/components/workflow/ExecutionTimeline";
import { Terminal, ShieldCheck, CheckCircle2, XCircle, Settings, Play } from "lucide-react";

export default function WorkflowWorkspacePage() {
    const [executions, setExecutions] = useState<any[]>([]);
    const [selectedExecution, setSelectedExecution] = useState<any | null>(null);

    const [currentBuilderName, setCurrentBuilderName] = useState("Alert Volatility Action Trigger");
    const [currentBuilderTrigger, setCurrentBuilderTrigger] = useState("MARKET_DATA");
    const [currentBuilderSteps, setCurrentBuilderSteps] = useState<any[]>([
        { name: "Execute Margins Check", action: "EXECUTE_RISK_CHECK" },
        { name: "Post Slack Alert", action: "SEND_NOTIFICATION" }
    ]);

    const [loading, setLoading] = useState(false);
    const [triggerLoading, setTriggerLoading] = useState(false);
    const [approvalLoading, setApprovalLoading] = useState(false);

    useEffect(() => {
        fetchExecutions();
    }, []);

    const fetchExecutions = async () => {
        setLoading(true);
        try {
            const res = await fetch("/api/workflow/executions");
            if (res.ok) {
                const data = await res.json();
                setExecutions(data);
                if (data.length > 0) {
                    setSelectedExecution(data[0]);
                }
            }
        } catch (e) {
            console.error(e);
        } finally {
            setLoading(false);
        }
    };

    const handleWorkflowDefined = async (wf: any) => {
        setCurrentBuilderName(wf.name);
        setCurrentBuilderTrigger(wf.trigger_type);
        setCurrentBuilderSteps(wf.steps);

        try {
            const res = await fetch("/api/workflow/define", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(wf)
            });
            if (res.ok) {
                alert("Workflow defined and published successfully.");
            }
        } catch (e) {
            console.error(e);
        }
    };

    const handleSimulateTrigger = async () => {
        setTriggerLoading(true);
        try {
            const res = await fetch("/api/workflow/trigger", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    event_type: currentBuilderTrigger,
                    workflow_id: "wf_risk_mitigate",
                    payload: {
                        "last_price": 165.2,
                        "margin_level": 1.45,
                        "symbol": "INFY"
                    }
                })
            });
            if (res.ok) {
                await fetchExecutions();
            }
        } catch (e) {
            console.error(e);
        } finally {
            setTriggerLoading(false);
        }
    };

    const handleApprovalAction = async (action: string) => {
        if (!selectedExecution) return;
        setApprovalLoading(true);
        try {
            const res = await fetch(`/api/workflow/approvals/${selectedExecution.execution_id}?action=${action}`, {
                method: "POST"
            });
            if (res.ok) {
                await fetchExecutions();
            }
        } catch (e) {
            console.error(e);
        } finally {
            setApprovalLoading(false);
        }
    };

    return (
        <div className="min-h-screen bg-zinc-950 text-zinc-100 p-8">

            {/* Workspace Header */}
            <div className="flex flex-col md:flex-row justify-between items-start gap-4 border-b border-zinc-900 pb-6 mb-8">
                <div>
                    <span className="bg-teal-900/30 text-teal-400 text-[10px] font-black uppercase px-2.5 py-1 rounded-full border border-teal-505/20">
                        Intelligent Automation & Allied Operations Bus
                    </span>
                    <h1 className="text-2xl font-bold tracking-tight text-white mt-2 flex items-center gap-2">
                        <Settings className="h-6 w-6 text-teal-400 animate-spin-slow" />
                        <span>Workflow & Automation Orchestrator</span>
                    </h1>
                    <p className="text-zinc-500 text-xs mt-1">
                        Build event-driven multi-step automation routes and query audit trial execution logs snapshots.
                    </p>
                </div>

                {/* Action Controls simulator */}
                <button
                    onClick={handleSimulateTrigger}
                    disabled={triggerLoading}
                    className="bg-teal-500 hover:bg-teal-650 font-bold px-4 py-2 rounded-xl text-xs text-zinc-950 transition-all flex items-center gap-1.5 shrink-0"
                >
                    <Play className="h-3.5 w-3.5" />
                    <span>{triggerLoading ? "Firing..." : "Trigger Simulation"}</span>
                </button>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

                {/* Main section: Visual editors & components - 2 Columns */}
                <div className="lg:col-span-2 space-y-6">
                    <WorkflowBuilder onWorkflowDefined={handleWorkflowDefined} />

                    <VisualFlowEditor
                        name={currentBuilderName}
                        triggerType={currentBuilderTrigger}
                        steps={currentBuilderSteps}
                    />
                </div>

                {/* Sidebar execution monitor controls */}
                <div className="space-y-6">

                    <WorkflowMonitor
                        executions={executions}
                        selectedExecutionId={selectedExecution?.execution_id || null}
                        onSelectExecution={(ex) => setSelectedExecution(ex)}
                        onRefresh={fetchExecutions}
                        loading={loading}
                    />

                    {/* Manager Approval Center Gating */}
                    {selectedExecution && selectedExecution.current_state === "WAITING_APPROVAL" && (
                        <div className="rounded-2xl border border-amber-500/20 bg-zinc-950/20 p-5 backdrop-blur-md">
                            <span className="text-[9px] font-bold text-amber-550 uppercase tracking-widest block mb-2">
                                Approval Gate Pending Action
                            </span>
                            <p className="text-xs text-zinc-300 mb-4 leading-relaxed">
                                Execution {selectedExecution.execution_id} is paused. Acknowledge or decline deployment check.
                            </p>

                            <div className="flex gap-3">
                                <button
                                    onClick={() => handleApprovalAction("APPROVE")}
                                    disabled={approvalLoading}
                                    className="flex-1 bg-emerald-500 hover:bg-emerald-600 text-zinc-950 font-bold py-1.5 rounded-lg text-[10px] flex items-center justify-center gap-1.5 transition-all"
                                >
                                    <CheckCircle2 className="h-3.5 w-3.5" />
                                    <span>Approve Step</span>
                                </button>

                                <button
                                    onClick={() => handleApprovalAction("REJECT")}
                                    disabled={approvalLoading}
                                    className="flex-1 bg-rose-500 hover:bg-rose-600 text-zinc-950 font-bold py-1.5 rounded-lg text-[10px] flex items-center justify-center gap-1.5 transition-all"
                                >
                                    <XCircle className="h-3.5 w-3.5" />
                                    <span>Reject Step</span>
                                </button>
                            </div>
                        </div>
                    )}

                    <ExecutionTimeline
                        executionId={selectedExecution?.execution_id || null}
                        stepHistory={selectedExecution?.step_history || []}
                        failureReason={selectedExecution?.failure_reason || null}
                    />

                </div>

            </div>

        </div>
    );
}
