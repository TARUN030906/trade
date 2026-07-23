"use client";

import React, { useState } from "react";
import { Send, ShieldAlert, Sliders, ToggleLeft } from "lucide-react";

interface DeploymentCenterProps {
    selectedSnapshot: any;
    onDeploy: (env: string, policy: any) => void;
    deployLoading: boolean;
}

export function DeploymentCenter({ selectedSnapshot, onDeploy, deployLoading }: DeploymentCenterProps) {
    const [env, setEnv] = useState("STAGING");
    const [policyType, setPolicyType] = useState("canary");
    const [canaryWeight, setCanaryWeight] = useState(0.20);

    const canDeploy = selectedSnapshot && (env !== "PRODUCTION" || selectedSnapshot.approval_status === "APPROVED");

    return (
        <div className="rounded-2xl border border-zinc-808 bg-zinc-950/20 p-6 backdrop-blur-md">
            <h3 className="text-xs font-bold text-purple-400 uppercase tracking-widest flex items-center gap-2">
                <Sliders className="h-4 w-4" />
                <span>Deployment Traffic Control</span>
            </h3>
            <p className="text-[10px] text-zinc-500 mt-1">
                Configure Blue-Green switches, Shadow runs, or shift Canary traffic weights to validation subsets.
            </p>

            <div className="mt-5 space-y-4">
                {/* Environment details */}
                <div className="grid grid-cols-2 gap-3">
                    <div>
                        <label className="text-[9px] text-zinc-500 uppercase font-semibold">Deployment Env</label>
                        <select
                            value={env}
                            onChange={(e) => setEnv(e.target.value)}
                            className="w-full bg-zinc-900 border border-zinc-800 rounded-lg px-2.5 py-1.5 text-xs text-zinc-300 focus:outline-none focus:border-purple-500/50 mt-1"
                        >
                            <option value="DEV">DEV</option>
                            <option value="STAGING">STAGING</option>
                            <option value="PRODUCTION">PRODUCTION</option>
                        </select>
                    </div>

                    <div>
                        <label className="text-[9px] text-zinc-500 uppercase font-semibold">Routing Class</label>
                        <select
                            value={policyType}
                            onChange={(e) => setPolicyType(e.target.value)}
                            className="w-full bg-zinc-900 border border-zinc-800 rounded-lg px-2.5 py-1.5 text-xs text-zinc-300 focus:outline-none focus:border-purple-500/50 mt-1"
                        >
                            <option value="canary">Canary Splicing</option>
                            <option value="blue_green">Blue-Green Switch</option>
                            <option value="shadow">Shadow (Silent Run)</option>
                        </select>
                    </div>
                </div>

                {/* Canary weights slide */}
                {policyType === "canary" && (
                    <div className="space-y-1.5 bg-zinc-900/10 border border-zinc-900 p-3 rounded-lg">
                        <div className="flex justify-between text-[10px] text-zinc-400 font-mono">
                            <span>Canary Split Weight</span>
                            <span className="font-bold text-purple-400">{(canaryWeight * 100).toFixed(0)}%</span>
                        </div>
                        <input
                            type="range"
                            min="0.0"
                            max="1.0"
                            step="0.05"
                            value={canaryWeight}
                            onChange={(e) => setCanaryWeight(Number(e.target.value))}
                            className="w-full h-1 bg-zinc-800 rounded-lg appearance-none cursor-pointer accent-purple-500"
                        />
                    </div>
                )}

                <button
                    onClick={() => onDeploy(env, { type: policyType, canary_weight: canaryWeight })}
                    disabled={deployLoading || !canDeploy}
                    className="w-full h-9 bg-purple-500 hover:bg-purple-650 disabled:opacity-30 disabled:hover:bg-purple-500 text-zinc-950 text-xs font-bold rounded-xl flex items-center justify-center gap-1.5 transition-all"
                >
                    {deployLoading ? (
                        <div className="h-4 w-4 animate-spin rounded-full border-2 border-zinc-950 border-t-transparent" />
                    ) : (
                        <Send className="h-3.5 w-3.5" />
                    )}
                    <span>Deploy Version to {env}</span>
                </button>

                {/* Safety governance notes */}
                {selectedSnapshot && env === "PRODUCTION" && selectedSnapshot.approval_status !== "APPROVED" && (
                    <div className="bg-rose-500/5 border border-rose-500/10 px-3 py-2.5 rounded-lg text-[9px] text-rose-400 font-mono flex gap-2">
                        <ShieldAlert className="h-4 w-4 text-rose-500 shrink-0" />
                        <span>Warning: Deploys to PRODUCTION are locked until model has APPROVED governance status.</span>
                    </div>
                )}
            </div>
        </div>
    );
}
