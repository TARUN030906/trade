"use client";

import React, { useEffect, useState } from "react";
import { authClient } from "../../lib/auth-client";
import { Laptop, Tablet, Smartphone, Compass, Trash2, ShieldCheck, RefreshCw } from "lucide-react";
import { toast } from "sonner";

interface Session {
    id: string;
    token_prefix: string;
    expires_at: string;
    device_name: string | null;
    ip_address: string | null;
    user_agent: string | null;
    is_trusted: boolean;
    last_active_at: string;
}

export const SessionManager: React.FC = () => {
    const [sessions, setSessions] = useState<Session[]>([]);
    const [isLoading, setIsLoading] = useState(true);

    const fetchSessions = async () => {
        setIsLoading(true);
        try {
            const response = await authClient.get("/sessions");
            setSessions(response.data);
        } catch {
            toast.error("Failed to load active sessions");
        } finally {
            setIsLoading(false);
        }
    };

    const handleRevoke = async (sessionId: string) => {
        try {
            await authClient.delete(`/sessions/${sessionId}`);
            toast.success("Session successfully revoked");
            setSessions(sessions.filter((s) => s.id !== sessionId));
        } catch {
            toast.error("Failed to revoke session");
        }
    };

    const handleRevokeAll = async () => {
        if (!confirm("Are you sure you want to terminate all other active sessions?")) return;
        try {
            await authClient.delete("/sessions");
            toast.success("All other sessions successfully terminated");
            fetchSessions();
        } catch {
            toast.error("Failed to terminate other sessions");
        }
    };

    const handleTrust = async (sessionId: string) => {
        try {
            const response = await authClient.put(`/sessions/${sessionId}/trust`);
            toast.success("Device marked as trusted");
            setSessions(sessions.map((s) => (s.id === sessionId ? response.data : s)));
        } catch {
            toast.error("Failed to update trust settings");
        }
    };

    useEffect(() => {
        fetchSessions();
    }, []);

    const getDeviceIcon = (userAgent: string | null) => {
        const ua = userAgent?.toLowerCase() || "";
        if (ua.includes("mobile") || ua.includes("iphone") || ua.includes("android")) {
            return <Smartphone className="h-5 w-5 text-emerald-500" />;
        }
        if (ua.includes("ipad") || ua.includes("tablet")) {
            return <Tablet className="h-5 w-5 text-indigo-500" />;
        }
        return <Laptop className="h-5 w-5 text-blue-500" />;
    };

    return (
        <div className="space-y-4">
            <div className="flex items-center justify-between">
                <div>
                    <h3 className="text-lg font-medium text-slate-900 dark:text-slate-100">
                        Active Device Sessions
                    </h3>
                    <p className="text-sm text-slate-500 dark:text-slate-400">
                        Manage your logged-in browser sessions across multiple devices and clear configurations.
                    </p>
                </div>
                <div className="flex gap-2">
                    <button
                        onClick={fetchSessions}
                        disabled={isLoading}
                        className="p-2 rounded-lg border border-slate-200 dark:border-slate-800 hover:bg-slate-100 dark:hover:bg-slate-900 transition-colors"
                        title="Refresh Sessions"
                    >
                        <RefreshCw className={`h-4 w-4 ${isLoading ? "animate-spin" : ""}`} />
                    </button>
                    {sessions.length > 1 && (
                        <button
                            onClick={handleRevokeAll}
                            className="text-xs font-semibold px-3 py-2 text-rose-500 border border-rose-200 dark:border-rose-950 hover:bg-rose-50 dark:hover:bg-rose-950/20 rounded-lg transition-colors"
                        >
                            Revoke All Other Sessions
                        </button>
                    )}
                </div>
            </div>

            {isLoading ? (
                <div className="text-center py-6 text-slate-400">Loading active sessions...</div>
            ) : sessions.length === 0 ? (
                <div className="text-center py-6 text-slate-400">No active sessions found.</div>
            ) : (
                <div className="divide-y divide-slate-100 dark:divide-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl overflow-hidden bg-white dark:bg-slate-950">
                    {sessions.map((session) => (
                        <div key={session.id} className="flex items-center justify-between p-4 hover:bg-slate-50 dark:hover:bg-slate-900/50 transition-colors">
                            <div className="flex items-start gap-3">
                                <div className="p-2.5 rounded-lg bg-slate-100 dark:bg-slate-900">
                                    {getDeviceIcon(session.user_agent)}
                                </div>
                                <div>
                                    <div className="flex items-center gap-1.5">
                                        <span className="font-semibold text-slate-900 dark:text-slate-100">
                                            {session.device_name || "Unknown Device"}
                                        </span>
                                        {session.is_trusted ? (
                                            <span className="flex items-center gap-0.5 text-[10px] font-bold uppercase tracking-wider text-emerald-600 dark:text-emerald-400 bg-emerald-50 dark:bg-emerald-950/30 px-1.5 py-0.5 rounded">
                                                <ShieldCheck className="h-3 w-3" /> Trusted
                                            </span>
                                        ) : (
                                            <button
                                                onClick={() => handleTrust(session.id)}
                                                className="text-[10px] text-slate-500 hover:text-slate-800 dark:hover:text-slate-200 underline"
                                            >
                                                Trust Device
                                            </button>
                                        )}
                                    </div>
                                    <div className="flex flex-wrap items-center gap-x-2.5 gap-y-0.5 text-xs text-slate-500 dark:text-slate-400 mt-0.5">
                                        <span>IP: {session.ip_address || "Unknown"}</span>
                                        <span>•</span>
                                        <span className="max-w-[200px] truncate" title={session.user_agent || ""}>
                                            Agent: {session.user_agent ? session.user_agent.split(" ")[0] : "Browser"}
                                        </span>
                                        <span>•</span>
                                        <span>Active: {new Date(session.last_active_at).toLocaleString()}</span>
                                    </div>
                                </div>
                            </div>

                            <button
                                onClick={() => handleRevoke(session.id)}
                                className="p-2 text-slate-400 hover:text-rose-500 hover:bg-rose-50 dark:hover:bg-rose-950/20 rounded-lg transition-colors"
                                title="Revoke Session"
                            >
                                <Trash2 className="h-4.5 w-4.5" />
                            </button>
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
};
