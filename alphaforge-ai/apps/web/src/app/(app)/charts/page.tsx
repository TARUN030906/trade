"use client";

import React, { useEffect } from "react";
import ChartWorkspace from "../../../components/chart/ChartWorkspace";
import MultiTimeframeSummaryWidget from "../../../components/ta/MultiTimeframeSummaryWidget";
import { useWorkspaceStore } from "../../../store/workspace-store";
import { useAuthStore } from "../../../store/auth-store";

export default function ChartsPage() {
    const initializeWorkspace = useWorkspaceStore((s) => s.initializeWorkspace);
    const activeWorkspaceId = useAuthStore((s) => s.activeWorkspaceId);
    const symbol = useWorkspaceStore((s) => s.panes[0]?.symbol || "RELIANCE");

    useEffect(() => {
        if (activeWorkspaceId) {
            initializeWorkspace(activeWorkspaceId);
        }
    }, [activeWorkspaceId, initializeWorkspace]);

    return (
        <div className="flex flex-col h-[calc(100vh-64px)] overflow-hidden">
            <div className="flex-1 min-h-0">
                <ChartWorkspace />
            </div>
            <div className="border-t border-slate-900 bg-slate-950 p-4">
                <MultiTimeframeSummaryWidget symbol={symbol} />
            </div>
        </div>
    );
}

