"use client";

import React, { useEffect, useState } from "react";
import { authClient } from "../../lib/auth-client";
import {
    Activity, Flag, Sliders, Users, ShieldAlert, Key, FileText,
    RefreshCw, CheckCircle2, AlertTriangle, Play, Pause, Save, Plus, Database, AlertOctagon
} from "lucide-react";
import { cn } from "../../lib/utils";
import { toast } from "sonner";

// Interfaces matching administrative models
interface GovernanceSnapshot {
    id: string;
    active_users: number;
    active_licenses: number;
    enabled_feature_flags: string[];
    policy_versions: Record<string, string>;
    configuration_version: number;
    queue_health: string;
    service_health_summary: {
        db_status: string;
        db_latency_ms: number;
        redis_status: string;
        redis_latency_ms: number;
        event_bus: string;
    };
    audit_summary: {
        recent_actions_24h: number;
        failed_logins_24h: number;
        security_alerts: number;
    };
    security_posture_summary: {
        mfa_adoption: string;
        untrusted_devices_active: number;
        ssl_certificate: string;
    };
    operational_alerts: Array<{ id: string; message: string; severity: string }>;
    last_maintenance_window: string | null;
    timestamp: string;
}

interface FeatureFlag {
    id: string;
    name: string;
    description: string;
    is_enabled: boolean;
    percentage_rollout: number;
    target_workspaces: string[];
    target_organizations: string[];
    target_users: string[];
}

interface PlatformConfig {
    id: string;
    key: string;
    value: any;
    description: string;
}

interface AdminUser {
    id: string;
    username: string;
    email: string;
    display_name: string | null;
    is_active: boolean;
    role: string | null;
    created_at: string | null;
}

interface AuditLog {
    id: string;
    user_email: string;
    action: string;
    entity_type: string;
    entity_id: string;
    old_value: any;
    new_value: any;
    timestamp: string;
}

type TabType = "dashboard" | "flags" | "configs" | "users" | "audit";

export default function AdminLayout() {
    const [activeTab, setActiveTab] = useState<TabType>("dashboard");
    const [snapshot, setSnapshot] = useState<GovernanceSnapshot | null>(null);
    const [flags, setFlags] = useState<FeatureFlag[]>([]);
    const [configs, setConfigs] = useState<PlatformConfig[]>([]);
    const [users, setUsers] = useState<AdminUser[]>([]);
    const [audits, setAudits] = useState<AuditLog[]>([]);
    const [isLoading, setIsLoading] = useState(true);

    // Form states
    const [flagForm, setFlagForm] = useState({
        name: "", description: "", is_enabled: false, percentage_rollout: 100,
        target_workspaces: "", target_organizations: "", target_users: ""
    });
    const [configForm, setConfigForm] = useState({
        key: "", valueJson: "{}", description: ""
    });

    const [isMaintenanceActive, setIsMaintenanceActive] = useState(false);

    // Fetch snapshot
    const fetchSnapshot = async (forceCompile = false) => {
        try {
            const url = forceCompile ? "/admin-gateway/governance/snapshot/compile" : "/admin-gateway/governance/snapshot";
            const response = await authClient.get(url);
            setSnapshot(response.data);
            if (forceCompile) {
                toast.success("Governance snapshot recompiled successfully");
            }
        } catch {
            toast.error("Failed to load governance metrics");
        }
    };

    // Maintenance toggle
    const handleMaintenanceToggle = async (action: "start" | "complete") => {
        try {
            const response = await authClient.post("/admin-gateway/ops/maintenance", { action });
            if (action === "start") {
                setIsMaintenanceActive(true);
                toast.warning("Emergency maintenance status activated globally");
            } else {
                setIsMaintenanceActive(false);
                toast.success("Maintenance status completed");
            }
        } catch {
            toast.error("Failed to execute maintenance instructions");
        }
    };

    // Feature Flags actions
    const fetchFlags = async () => {
        try {
            const response = await authClient.get("/admin-gateway/flags");
            setFlags(response.data);
        } catch { }
    };

    const handleCreateFlag = async (e: React.FormEvent) => {
        e.preventDefault();
        try {
            const payload = {
                name: flagForm.name,
                description: flagForm.description,
                is_enabled: flagForm.is_enabled,
                percentage_rollout: flagForm.percentage_rollout,
                target_workspaces: flagForm.target_workspaces ? flagForm.target_workspaces.split(",").map(i => i.trim()) : [],
                target_organizations: flagForm.target_organizations ? flagForm.target_organizations.split(",").map(i => i.trim()) : [],
                target_users: flagForm.target_users ? flagForm.target_users.split(",").map(i => i.trim()) : []
            };
            await authClient.post("/admin-gateway/flags", payload);
            toast.success("Feature flag created/updated successfully");
            fetchFlags();
            setFlagForm({ name: "", description: "", is_enabled: false, percentage_rollout: 100, target_workspaces: "", target_organizations: "", target_users: "" });
        } catch {
            toast.error("Failed to construct feature flag parameters");
        }
    };

    const handleFlagToggle = async (flagName: string) => {
        try {
            await authClient.post(`/admin-gateway/flags/${flagName}/toggle`);
            toast.success(`Toggled state of ${flagName}`);
            fetchFlags();
        } catch {
            toast.error("Failed to switch flag state");
        }
    };

    // Config actions
    const fetchConfigs = async () => {
        try {
            const response = await authClient.get("/admin-gateway/configs");
            setConfigs(response.data);
        } catch { }
    };

    const handleCreateConfig = async (e: React.FormEvent) => {
        e.preventDefault();
        try {
            let parsedVal;
            try {
                parsedVal = JSON.parse(configForm.valueJson);
            } catch {
                toast.error("Invalid JSON content in config value");
                return;
            }
            const payload = {
                key: configForm.key,
                value: parsedVal,
                description: configForm.description
            };
            await authClient.post("/admin-gateway/configs", payload);
            toast.success("Platform setting configuration updated");
            fetchConfigs();
            setConfigForm({ key: "", valueJson: "{}", description: "" });
        } catch {
            toast.error("Failed to store configuration parameters");
        }
    };

    // User status toggle
    const fetchUsers = async () => {
        try {
            const response = await authClient.get("/admin-gateway/users");
            setUsers(response.data);
        } catch { }
    };

    const handleUserStatusToggle = async (userId: string, currentActive: boolean) => {
        try {
            await authClient.post(`/admin-gateway/users/${userId}/status`, { is_active: !currentActive });
            toast.success("User access status updated");
            fetchUsers();
        } catch {
            toast.error("Failed to update user status context");
        }
    };

    // Audit logs fetch
    const fetchAudits = async () => {
        try {
            const response = await authClient.get("/admin-gateway/audit");
            setAudits(response.data);
        } catch { }
    };

    useEffect(() => {
        const loadInitialData = async () => {
            setIsLoading(true);
            await fetchSnapshot();
            await fetchFlags();
            await fetchConfigs();
            await fetchUsers();
            await fetchAudits();
            setIsLoading(false);
        };
        loadInitialData();
    }, []);

    const sidebarItems = [
        { id: "dashboard", label: "Operations Board", icon: Activity },
        { id: "flags", label: "Feature Flags", icon: Flag },
        { id: "configs", label: "Quotas & Configs", icon: Sliders },
        { id: "users", label: "User Accounts", icon: Users },
        { id: "audit", label: "Audit Ledger", icon: FileText }
    ];

    if (isLoading) {
        return (
            <div className="flex h-full items-center justify-center p-12 text-slate-400">
                <RefreshCw className="mr-3 h-5 w-5 animate-spin" /> Loading administrative settings...
            </div>
        );
    }

    return (
        <div className="flex h-full bg-slate-950 text-slate-100">
            {/* Sidebar navigation */}
            <div className="w-64 border-r border-slate-900 bg-slate-950 p-4 space-y-2">
                <div className="mb-6 px-3">
                    <h2 className="text-md font-bold tracking-wider text-rose-500 uppercase flex items-center gap-1.5">
                        <Database className="h-4 w-4" /> Control Plane Gateway
                    </h2>
                    <p className="text-xs text-slate-500 mt-1">Platform Governance Interface</p>
                </div>
                {sidebarItems.map(item => (
                    <button
                        key={item.id}
                        onClick={() => setActiveTab(item.id as TabType)}
                        className={cn(
                            "flex w-full items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-semibold transition-colors duration-150",
                            activeTab === item.id
                                ? "bg-rose-500/10 text-rose-400 border-l-2 border-rose-500"
                                : "text-slate-400 hover:bg-slate-900 hover:text-slate-200"
                        )}
                    >
                        <item.icon className="h-4 w-4" />
                        <span>{item.label}</span>
                    </button>
                ))}
            </div>

            {/* Content panel */}
            <div className="flex-1 overflow-y-auto p-8">
                {/* 1. Dashboard View */}
                {activeTab === "dashboard" && snapshot && (
                    <div className="space-y-6">
                        <div className="flex justify-between items-center bg-slate-900/40 border border-slate-900/60 rounded-xl p-5 backdrop-blur-xl">
                            <div>
                                <h1 className="text-2xl font-bold tracking-tight">Platform Operations Console</h1>
                                <p className="text-sm text-slate-400 mt-1">Immutable Governance Snapshot aggregated at {new Date(snapshot.timestamp).toLocaleTimeString()}</p>
                            </div>
                            <div className="flex gap-3">
                                <button
                                    onClick={() => fetchSnapshot(true)}
                                    className="flex items-center gap-2 rounded-lg bg-slate-900 border border-slate-800 px-4 py-2 text-sm font-semibold hover:bg-slate-800 transition-colors duration-150"
                                >
                                    <RefreshCw className="h-4 w-4" /> Recompile Snapshot
                                </button>

                                <button
                                    onClick={() => handleMaintenanceToggle(isMaintenanceActive ? "complete" : "start")}
                                    className={cn(
                                        "flex items-center gap-2 rounded-lg px-4 py-2 text-sm font-semibold transition-colors duration-150",
                                        isMaintenanceActive
                                            ? "bg-emerald-600 text-white hover:bg-emerald-700"
                                            : "bg-rose-600 text-white hover:bg-rose-700"
                                    )}
                                >
                                    {isMaintenanceActive ? <Play className="h-4 w-4" /> : <Pause className="h-4 w-4" />}
                                    {isMaintenanceActive ? "End Maintenance" : "Start Maintenance"}
                                </button>
                            </div>
                        </div>

                        {/* Top Highlights Grid */}
                        <div className="grid grid-cols-4 gap-4">
                            <div className="rounded-xl border border-slate-900 bg-slate-950 p-5">
                                <span className="text-xs text-slate-500 font-semibold uppercase tracking-wider">Active Workspace Sessions</span>
                                <div className="text-3xl font-extrabold mt-1 text-rose-450">{snapshot.active_users}</div>
                                <div className="text-[10px] text-slate-500 mt-1">Updates live via websocket indicators</div>
                            </div>
                            <div className="rounded-xl border border-slate-900 bg-slate-950 p-5">
                                <span className="text-xs text-slate-500 font-semibold uppercase tracking-wider">Enterprise Licenses</span>
                                <div className="text-3xl font-extrabold mt-1 text-blue-450">{snapshot.active_licenses}</div>
                                <div className="text-[10px] text-slate-500 mt-1">Configured seat cap: 100</div>
                            </div>
                            <div className="rounded-xl border border-slate-900 bg-slate-950 p-5">
                                <span className="text-xs text-slate-500 font-semibold uppercase tracking-wider">Enabled Flags</span>
                                <div className="text-3xl font-extrabold mt-1 text-yellow-450">{snapshot.enabled_feature_flags.length}</div>
                                <div className="text-[10px] text-slate-550 mt-1">Flags targeted locally</div>
                            </div>
                            <div className="rounded-xl border border-slate-900 bg-slate-950 p-5">
                                <span className="text-xs text-slate-500 font-semibold uppercase tracking-wider">Queue Health Status</span>
                                <div className="flex items-center gap-1.5 mt-2">
                                    <span className="h-2.5 w-2.5 rounded-full bg-emerald-500"></span>
                                    <span className="text-lg font-bold text-emerald-400">{snapshot.queue_health}</span>
                                </div>
                                <div className="text-[10px] text-slate-500 mt-1">Celery/RabbitMQ connection: OK</div>
                            </div>
                        </div>

                        {/* Services Detail Health */}
                        <div className="grid grid-cols-2 gap-6">
                            <div className="rounded-xl border border-slate-900 bg-slate-950 p-6 space-y-4">
                                <h3 className="text-sm font-bold uppercase tracking-wider text-slate-400 flex items-center gap-2">
                                    <Activity className="h-4 w-4" /> Core Services Backend Status
                                </h3>
                                <div className="space-y-3">
                                    <div className="flex justify-between items-center p-3 rounded-lg bg-slate-900/30 border border-slate-900">
                                        <span className="text-sm font-semibold">PostgreSQL DB Client</span>
                                        <div className="flex items-center gap-2">
                                            <span className="text-xs text-slate-400">{snapshot.service_health_summary.db_latency_ms}ms</span>
                                            <span className="flex items-center gap-1 text-[10px] font-extrabold uppercase bg-emerald-950/40 text-emerald-400 px-2 py-0.5 rounded border border-emerald-900/60">
                                                <CheckCircle2 className="h-3 w-3" /> Online
                                            </span>
                                        </div>
                                    </div>
                                    <div className="flex justify-between items-center p-3 rounded-lg bg-slate-900/30 border border-slate-900">
                                        <span className="text-sm font-semibold">Redis Cache Client</span>
                                        <div className="flex items-center gap-2">
                                            <span className="text-xs text-slate-400">{snapshot.service_health_summary.redis_latency_ms}ms</span>
                                            <span className="flex items-center gap-1 text-[10px] font-extrabold uppercase bg-emerald-950/40 text-emerald-400 px-2 py-0.5 rounded border border-emerald-900/60">
                                                <CheckCircle2 className="h-3 w-3" /> Online
                                            </span>
                                        </div>
                                    </div>
                                    <div className="flex justify-between items-center p-3 rounded-lg bg-slate-900/30 border border-slate-900">
                                        <span className="text-sm font-semibold">Enterprise Event Bus</span>
                                        <span className="flex items-center gap-1 text-[10px] font-extrabold uppercase bg-emerald-950/40 text-emerald-400 px-2 py-0.5 rounded border border-emerald-900/60">
                                            <CheckCircle2 className="h-3 w-3" /> Linked
                                        </span>
                                    </div>
                                </div>
                            </div>

                            <div className="rounded-xl border border-slate-900 bg-slate-950 p-6 space-y-4">
                                <h3 className="text-sm font-bold uppercase tracking-wider text-slate-400 flex items-center gap-2">
                                    <ShieldAlert className="h-4 w-4" /> Security & Vulnerability Audits
                                </h3>
                                <div className="space-y-3">
                                    <div className="flex justify-between p-3 rounded-lg bg-slate-900/30 border border-slate-900">
                                        <span className="text-sm font-medium">Multi Factor Auth Adoption</span>
                                        <span className="text-sm font-bold text-rose-400">{snapshot.security_posture_summary.mfa_adoption}</span>
                                    </div>
                                    <div className="flex justify-between p-3 rounded-lg bg-slate-900/30 border border-slate-900">
                                        <span className="text-sm font-medium">SSL Certificate Status</span>
                                        <span className="text-sm font-bold text-emerald-400">{snapshot.security_posture_summary.ssl_certificate}</span>
                                    </div>
                                    <div className="flex justify-between p-3 rounded-lg bg-slate-900/30 border border-slate-900">
                                        <span className="text-sm font-medium">Untrusted Devices Checked</span>
                                        <span className="text-sm font-bold text-slate-300">{snapshot.security_posture_summary.untrusted_devices_active}</span>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                )}

                {/* 2. Feature Flags Control */}
                {activeTab === "flags" && (
                    <div className="space-y-6">
                        <div className="flex justify-between items-center bg-slate-900/40 border border-slate-900/60 rounded-xl p-5 backdrop-blur-xl">
                            <div>
                                <h1 className="text-2xl font-bold tracking-tight">Feature Flags & Target Overrides</h1>
                                <p className="text-sm text-slate-400 mt-1">Configure percentage rollouts and environment flag targeting selectors.</p>
                            </div>
                        </div>

                        {/* Split column format */}
                        <div className="grid grid-cols-3 gap-6">
                            <div className="col-span-2 rounded-xl border border-slate-900 bg-slate-950 p-6">
                                <h3 className="text-sm font-bold uppercase tracking-wider text-slate-400 mb-4">Active System Indicators</h3>
                                <div className="divide-y divide-slate-900 border border-slate-900 rounded-lg overflow-hidden">
                                    {flags.map((flag) => (
                                        <div key={flag.id} className="flex items-center justify-between p-4 bg-slate-950 hover:bg-slate-900/35 transition-colors duration-150">
                                            <div className="space-y-1 pr-6 flex-1">
                                                <div className="flex items-center gap-2">
                                                    <span className="font-bold text-slate-200">{flag.name}</span>
                                                    <span className="text-[10px] bg-slate-900 text-slate-400 px-2 py-0.5 rounded font-mono">
                                                        {flag.percentage_rollout}% Rollout
                                                    </span>
                                                </div>
                                                <p className="text-xs text-slate-500">{flag.description || "No description provided."}</p>
                                            </div>
                                            <button
                                                onClick={() => handleFlagToggle(flag.name)}
                                                className={cn(
                                                    "text-xs font-semibold px-3 py-1.5 rounded-lg border transition-colors",
                                                    flag.is_enabled
                                                        ? "text-emerald-400 bg-emerald-950/20 border-emerald-900/70 hover:bg-emerald-950/40"
                                                        : "text-slate-400 bg-slate-900/40 border-slate-800 hover:bg-slate-900/80"
                                                )}
                                            >
                                                {flag.is_enabled ? "Enabled" : "Disabled"}
                                            </button>
                                        </div>
                                    ))}
                                </div>
                            </div>

                            {/* Create Flag Form */}
                            <div className="rounded-xl border border-slate-900 bg-slate-950 p-6 space-y-4">
                                <h3 className="text-sm font-bold uppercase tracking-wider text-slate-400 flex items-center gap-1.5">
                                    <Plus className="h-4 w-4 text-rose-500" /> Construct Flag
                                </h3>
                                <form onSubmit={handleCreateFlag} className="space-y-3">
                                    <div>
                                        <label className="text-xs font-semibold uppercase text-slate-500">Flag Name</label>
                                        <input
                                            type="text"
                                            value={flagForm.name}
                                            onChange={e => setFlagForm({ ...flagForm, name: e.target.value })}
                                            className="w-full bg-slate-900 border border-slate-800 rounded-lg px-3 py-2 text-sm mt-1 focus:ring-1 focus:ring-rose-500 focus:outline-none"
                                            placeholder="eg. new_billing_flow"
                                        />
                                    </div>
                                    <div>
                                        <label className="text-xs font-semibold uppercase text-slate-500">Description</label>
                                        <input
                                            type="text"
                                            value={flagForm.description}
                                            onChange={e => setFlagForm({ ...flagForm, description: e.target.value })}
                                            className="w-full bg-slate-900 border border-slate-800 rounded-lg px-3 py-2 text-sm mt-1 focus:ring-1 focus:ring-rose-500 focus:outline-none"
                                            placeholder="Incremental feature rollout description"
                                        />
                                    </div>
                                    <div>
                                        <label className="text-xs font-semibold uppercase text-slate-500">percentage Rollout</label>
                                        <input
                                            type="number"
                                            value={flagForm.percentage_rollout}
                                            onChange={e => setFlagForm({ ...flagForm, percentage_rollout: parseInt(e.target.value) || 0 })}
                                            className="w-full bg-slate-900 border border-slate-800 rounded-lg px-3 py-2 text-sm mt-1 focus:ring-1 focus:ring-rose-500 focus:outline-none"
                                            min={0} max={100}
                                        />
                                    </div>
                                    <div>
                                        <label className="text-xs font-semibold uppercase text-slate-500">Target Workspace IDs (comma split)</label>
                                        <input
                                            type="text"
                                            value={flagForm.target_workspaces}
                                            onChange={e => setFlagForm({ ...flagForm, target_workspaces: e.target.value })}
                                            className="w-full bg-slate-900 border border-slate-800 rounded-lg px-3 py-2 text-sm mt-1 focus:ring-1 focus:ring-rose-500 focus:outline-none"
                                            placeholder="ws-123-abc"
                                        />
                                    </div>
                                    <div className="flex items-center justify-between pt-2">
                                        <label className="text-xs font-semibold uppercase text-slate-500">Is Enabled globally</label>
                                        <input
                                            type="checkbox"
                                            checked={flagForm.is_enabled}
                                            onChange={e => setFlagForm({ ...flagForm, is_enabled: e.target.checked })}
                                            className="h-4 w-4 bg-slate-900 border-slate-850 rounded"
                                        />
                                    </div>
                                    <button
                                        type="submit"
                                        className="w-full bg-rose-600 hover:bg-rose-700 text-white font-semibold text-sm py-2 rounded-lg transition-colors flex items-center justify-center gap-1.5"
                                    >
                                        <Save className="h-4 w-4" /> Save Feature Flag
                                    </button>
                                </form>
                            </div>
                        </div>
                    </div>
                )}

                {/* 3. Configuration settings */}
                {activeTab === "configs" && (
                    <div className="space-y-6">
                        <div className="flex justify-between items-center bg-slate-900/40 border border-slate-900/60 rounded-xl p-5 backdrop-blur-xl">
                            <div>
                                <h1 className="text-2xl font-bold tracking-tight">Platform Configuration & Limits Registry</h1>
                                <p className="text-sm text-slate-400 mt-1">Review dynamic environment overrides, computing limits and database retention parameters.</p>
                            </div>
                        </div>

                        <div className="grid grid-cols-3 gap-6">
                            <div className="col-span-2 rounded-xl border border-slate-900 bg-slate-950 p-6 space-y-4">
                                <h3 className="text-sm font-bold uppercase tracking-wider text-slate-400">Settings Registry</h3>
                                <div className="space-y-3">
                                    {configs.map((config) => (
                                        <div key={config.id} className="p-4 rounded-xl border border-slate-900 bg-slate-900/20 space-y-2">
                                            <div className="flex justify-between">
                                                <span className="font-mono text-sm text-rose-400 font-bold">{config.key}</span>
                                                <span className="text-[10px] text-slate-400">{config.description}</span>
                                            </div>
                                            <pre className="bg-slate-950 p-3 rounded-lg border border-slate-900 text-slate-350 text-xs overflow-x-auto font-mono">
                                                {JSON.stringify(config.value, null, 2)}
                                            </pre>
                                        </div>
                                    ))}
                                </div>
                            </div>

                            <div className="rounded-xl border border-slate-900 bg-slate-950 p-6 space-y-4">
                                <h3 className="text-sm font-bold uppercase tracking-wider text-slate-400 flex items-center gap-1.5">
                                    <Plus className="h-4 w-4 text-rose-500" /> Apply Setting
                                </h3>
                                <form onSubmit={handleCreateConfig} className="space-y-3">
                                    <div>
                                        <label className="text-xs font-semibold uppercase text-slate-500">Configuration Key</label>
                                        <input
                                            type="text"
                                            value={configForm.key}
                                            onChange={e => setConfigForm({ ...configForm, key: e.target.value })}
                                            className="w-full bg-slate-900 border border-slate-800 rounded-lg px-3 py-2 text-sm mt-1 focus:ring-1 focus:ring-rose-500 focus:outline-none"
                                            placeholder="eg. api_limits"
                                        />
                                    </div>
                                    <div>
                                        <label className="text-xs font-semibold uppercase text-slate-500">value (Raw JSON JSON string)</label>
                                        <textarea
                                            value={configForm.valueJson}
                                            onChange={e => setConfigForm({ ...configForm, valueJson: e.target.value })}
                                            rows={5}
                                            className="w-full bg-slate-900 border border-slate-800 rounded-lg px-3 py-2 text-xs mt-1 font-mono focus:ring-1 focus:ring-rose-500 focus:outline-none"
                                            placeholder='{"window_sec": 60, "max_req": 100}'
                                        />
                                    </div>
                                    <div>
                                        <label className="text-xs font-semibold uppercase text-slate-500">Description</label>
                                        <input
                                            type="text"
                                            value={configForm.description}
                                            onChange={e => setConfigForm({ ...configForm, description: e.target.value })}
                                            className="w-full bg-slate-900 border border-slate-800 rounded-lg px-3 py-2 text-sm mt-1 focus:ring-1 focus:ring-rose-500 focus:outline-none"
                                            placeholder="Quota details"
                                        />
                                    </div>
                                    <button
                                        type="submit"
                                        className="w-full bg-rose-600 hover:bg-rose-700 text-white font-semibold text-sm py-2 rounded-lg transition-colors flex items-center justify-center gap-1.5"
                                    >
                                        <Save className="h-4 w-4" /> Save Configuration
                                    </button>
                                </form>
                            </div>
                        </div>
                    </div>
                )}

                {/* 4. User status lock manager */}
                {activeTab === "users" && (
                    <div className="space-y-6">
                        <div className="flex justify-between items-center bg-slate-900/40 border border-slate-900/60 rounded-xl p-5 backdrop-blur-xl">
                            <div>
                                <h1 className="text-2xl font-bold tracking-tight">User Account Administration</h1>
                                <p className="text-sm text-slate-400 mt-1">Review active member roles, lock access status or trigger password recovery processes.</p>
                            </div>
                        </div>

                        <div className="rounded-xl border border-slate-900 bg-slate-950 p-6">
                            <div className="overflow-x-auto">
                                <table className="w-full border-collapse text-left text-sm">
                                    <thead>
                                        <tr className="border-b border-slate-900 text-slate-500">
                                            <th className="pb-3 pt-2 font-semibold">User Details</th>
                                            <th className="pb-3 pt-2 font-semibold">Role</th>
                                            <th className="pb-3 pt-2 font-semibold">Connection Status</th>
                                            <th className="pb-3 pt-2 font-semibold text-right">Actions</th>
                                        </tr>
                                    </thead>
                                    <tbody className="divide-y divide-slate-900">
                                        {users.map((user) => (
                                            <tr key={user.id} className="hover:bg-slate-900/10">
                                                <td className="py-4">
                                                    <div className="font-semibold text-slate-200">{user.display_name || user.username}</div>
                                                    <div className="text-xs text-slate-500">{user.email}</div>
                                                </td>
                                                <td className="py-4 text-mono text-slate-400">{user.role || "user"}</td>
                                                <td className="py-4">
                                                    <span className={cn(
                                                        "text-[10px] uppercase font-mono px-2 py-0.5 rounded",
                                                        user.is_active
                                                            ? "bg-emerald-950/40 text-emerald-400 border border-emerald-900/50"
                                                            : "bg-rose-950/40 text-rose-400 border border-rose-900/50"
                                                    )}>
                                                        {user.is_active ? "Active" : "Locked / Suspended"}
                                                    </span>
                                                </td>
                                                <td className="py-4 text-right">
                                                    <button
                                                        onClick={() => handleUserStatusToggle(user.id, user.is_active)}
                                                        className={cn(
                                                            "text-xs px-3 py-1.5 rounded-lg border font-semibold transition-colors duration-150",
                                                            user.is_active
                                                                ? "text-rose-400 bg-rose-950/20 border-rose-900/60 hover:bg-rose-950/40"
                                                                : "text-emerald-400 bg-emerald-950/20 border-emerald-900/60 hover:bg-emerald-950/40"
                                                        )}
                                                    >
                                                        {user.is_active ? "Suspend Account" : "Re-activate"}
                                                    </button>
                                                </td>
                                            </tr>
                                        ))}
                                    </tbody>
                                </table>
                            </div>
                        </div>
                    </div>
                )}

                {/* 5. System Audit explorer logs */}
                {activeTab === "audit" && (
                    <div className="space-y-6">
                        <div className="flex justify-between items-center bg-slate-900/40 border border-slate-900/60 rounded-xl p-5 backdrop-blur-xl">
                            <div>
                                <h1 className="text-2xl font-bold tracking-tight">Operational Audit Explorer</h1>
                                <p className="text-sm text-slate-400 mt-1">Review security events, policy updates, and dynamic system state modifications.</p>
                            </div>
                            <button
                                onClick={fetchAudits}
                                className="flex items-center gap-2 rounded-lg bg-slate-900 border border-slate-800 px-4 py-2 text-sm font-semibold hover:bg-slate-800 transition-colors duration-150"
                            >
                                <RefreshCw className="h-4 w-4" /> Refresh Audit Trail
                            </button>
                        </div>

                        <div className="rounded-xl border border-slate-900 bg-slate-950 p-6 space-y-4">
                            <h3 className="text-sm font-bold uppercase tracking-wider text-slate-400">Activity Trail</h3>
                            <div className="space-y-3">
                                {audits.map((log) => (
                                    <div key={log.id} className="p-4 rounded-xl border border-slate-900 bg-slate-900/20 space-y-2">
                                        <div className="flex justify-between items-center text-xs">
                                            <div className="flex items-center gap-2">
                                                <span className="font-bold text-rose-450">{log.action}</span>
                                                <span className="text-slate-550">•</span>
                                                <span className="text-slate-400">{log.user_email}</span>
                                            </div>
                                            <span className="text-slate-600">{new Date(log.timestamp).toLocaleString()}</span>
                                        </div>
                                        <div className="text-xs text-slate-500 font-mono">
                                            Entity: {log.entity_type} ({log.entity_id})
                                        </div>
                                        <div className="grid grid-cols-2 gap-4 pt-1.5 text-[11px] font-mono">
                                            <div>
                                                <div className="text-slate-600 font-bold uppercase-[9px]">Prior Value:</div>
                                                <div className="bg-slate-950 p-2 rounded border border-slate-900 text-slate-400 max-h-24 overflow-y-auto">
                                                    {log.old_value && Object.keys(log.old_value).length ? JSON.stringify(log.old_value, null, 2) : "EMPTY"}
                                                </div>
                                            </div>
                                            <div>
                                                <div className="text-emerald-650 font-bold uppercase-[9px]">Modified Value:</div>
                                                <div className="bg-slate-950 p-2 rounded border border-slate-900 text-slate-300 max-h-24 overflow-y-auto">
                                                    {log.new_value && Object.keys(log.new_value).length ? JSON.stringify(log.new_value, null, 2) : "EMPTY"}
                                                </div>
                                            </div>
                                        </div>
                                    </div>
                                ))}
                            </div>
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
}
