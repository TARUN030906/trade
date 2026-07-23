"use client";

import React, { useState } from "react";
import { ShieldCheck, XCircle, FileText, Lock } from "lucide-react";

interface ApprovalConsoleProps {
    selectedSnapshot: any;
    onApprove: (snapshotId: string, status: string, notes: string) => void;
    approvalLoading: boolean;
}

export function ApprovalConsole({ selectedSnapshot, onApprove, approvalLoading }: ApprovalConsoleProps) {
    const [notes, setNotes] = useState("");

    if (!selectedSnapshot) {
        return (
            <div className="rounded-2xl border border-zinc-808 bg-zinc-950/20 p-6 backdrop-blur-md text-zinc-550 text-center text-xs flex items-center justify-center h-48">
                Select a snapshot from the registry to evaluate governance controls.
            </div>
        );
    }

    return (
        <div className="rounded-2xl border border-zinc-808 bg-zinc-950/20 p-6 backdrop-blur-md">
            <h3 className="text-xs font-bold text-emerald-400 shortcut uppercase tracking-widest flex items-center gap-2">
                <ShieldCheck className="h-4 w-4 text-emerald-400" />
                <span>Governors Approval Console</span>
            </h3>
            <p className="text-[10px] text-zinc-500 mt-1">
                Transition models from Experimentation to Validated states. Signed approvals are required for Prod deployments.
            </p>

            {/* Selected Snapshot Info */}
            <div className="mt-4 bg-zinc-900/10 border border-zinc-900 px-3.5 py-3 rounded-lg text-xs space-y-1.5">
                <div className="flex justify-between items-center text-zinc-400 font-mono text-[9px]">
                    <span>Snapshot ID:</span>
                    <span>{selectedSnapshot.id}</span>
                </div>
                <div className="flex justify-between items-center text-zinc-300">
                    <span className="font-semibold">{selectedSnapshot.model_id}</span>
                    <span className="font-mono text-zinc-400">Ver: {selectedSnapshot.model_version}</span>
                </div>
            </div>

            <div className="mt-4 space-y-3.5">
                <div>
                    <label className="text-[9px] text-zinc-500 uppercase font-semibold flex items-center gap-1">
                        <FileText className="h-3.5 w-3.5 text-zinc-600" />
                        <span>Audit sign-off notes & reviews</span>
                    </label>
                    <textarea
                        value={notes}
                        onChange={(e) => setNotes(e.target.value)}
                        placeholder="Add policy validation review notes, safety checks, or compliance comments..."
                        rows={3}
                        className="w-full bg-zinc-900 border border-zinc-800 rounded-lg px-2.5 py-2 text-xs text-zinc-350 mt-1.5 focus:outline-none focus:border-emerald-500/50 resize-none"
                    />
                </div>

                {/* Buttons */}
                <div className="grid grid-cols-2 gap-3.5">
                    <button
                        onClick={() => onApprove(selectedSnapshot.id, "APPROVED", notes)}
                        disabled={approvalLoading}
                        className="h-8.5 bg-emerald-500 hover:bg-emerald-600 disabled:opacity-50 text-zinc-950 text-xs font-bold rounded-xl flex items-center justify-center gap-1.5 transition-all"
                    >
                        <ShieldCheck className="h-4 w-4" />
                        <span>Approve Model</span>
                    </button>

                    <button
                        onClick={() => onApprove(selectedSnapshot.id, "REJECTED", notes)}
                        disabled={approvalLoading}
                        className="h-8.5 bg-rose-500/10 hover:bg-rose-500/20 disabled:opacity-50 text-rose-400 text-xs font-bold border border-rose-500/20 rounded-xl flex items-center justify-center gap-1.5 transition-all"
                    >
                        <XCircle className="h-4 w-4" />
                        <span>Reject Model</span>
                    </button>
                </div>
            </div>
        </div>
    );
}
