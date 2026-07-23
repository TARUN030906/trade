"use client";

import React, { useState, useEffect } from "react";
import { PluginMarketplace } from "@/components/plugin/PluginMarketplace";
import { PluginManager } from "@/components/plugin/PluginManager";
import { CapabilityViewer } from "@/components/plugin/CapabilityViewer";
import { DeveloperPortal } from "@/components/plugin/DeveloperPortal";
import { Terminal, ShieldCheck, Sparkles, RefreshCw, Cpu } from "lucide-react";

export default function DeveloperWorkspacePage() {
    const [catalog, setCatalog] = useState<any[]>([]);
    const [snapshots, setSnapshots] = useState<any[]>([]);
    const [loading, setLoading] = useState(false);
    const [managerLoading, setManagerLoading] = useState(false);

    useEffect(() => {
        fetchMarketplace();
    }, []);

    const fetchMarketplace = async () => {
        setLoading(true);
        try {
            const res = await fetch("/api/plugin/marketplace");
            if (res.ok) {
                const data = await res.json();
                setCatalog(data);
            }
        } catch (e) {
            console.error(e);
        } finally {
            setLoading(false);
        }
    };

    const handleInstall = async (plugin: any) => {
        try {
            const res = await fetch("/api/plugin/install", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    manifest: {
                        plugin_id: plugin.plugin_id,
                        version: plugin.version,
                        publisher_id: plugin.author,
                        manifest_version: "1.0.0",
                        capabilities: plugin.granted_capabilities,
                        permissions: plugin.active_permissions,
                        compatibility: ">=1.0.0",
                        digital_signature: "sig_marketplace_verified_key"
                    }
                })
            });
            if (res.ok) {
                alert(`${plugin.name} deployed successfully inside sandbox environment.`);

                // Append to running snapshots state
                const newSnap = {
                    plugin_id: plugin.plugin_id,
                    version: plugin.version,
                    publisher_id: plugin.author,
                    granted_capabilities: plugin.granted_capabilities,
                    active_permissions: plugin.active_permissions,
                    runtime_state: "ACTIVE",
                    resource_usage: { cpu_pct: 0.15, memory_mb: 22.4 },
                    api_call_metrics: { calls: 0, errors: 0 },
                    error_log_summary: ["Plugin loaded in isolated runtime partition."]
                };
                setSnapshots((prev) => {
                    if (prev.some((s) => s.plugin_id === plugin.plugin_id)) return prev;
                    return [...prev, newSnap];
                });
            }
        } catch (e) {
            console.error(e);
        }
    };

    const handleToggle = async (pluginId: string, active: boolean) => {
        try {
            const res = await fetch(`/api/plugin/toggle/${pluginId}?active=${active}`, {
                method: "POST"
            });
            if (res.ok) {
                setSnapshots((prev) =>
                    prev.map((s) => (s.plugin_id === pluginId ? { ...s, runtime_state: active ? "ACTIVE" : "INACTIVE" } : s))
                );
            }
        } catch (e) {
            console.error(e);
        }
    };

    const handleSimulateRun = async (pluginId: string, cap: string, action: string, mem: number) => {
        setManagerLoading(true);
        try {
            const res = await fetch(`/api/plugin/execute/${pluginId}?required_capability=${cap}&required_action=${action}&simulated_mem=${mem}`, {
                method: "POST"
            });
            if (res.ok) {
                const resultData = await res.json();
                setSnapshots((prev) =>
                    prev.map((s) =>
                        s.plugin_id === pluginId
                            ? {
                                ...s,
                                runtime_state: resultData.execute_status === "COMPLETED" ? "ACTIVE" : "ERROR",
                                resource_usage: resultData.metrics,
                                api_call_metrics: {
                                    calls: s.api_call_metrics.calls + 1,
                                    errors: resultData.execute_status === "COMPLETED" ? s.api_call_metrics.errors : s.api_call_metrics.errors + 1
                                },
                                error_log_summary: resultData.sandbox_error
                                    ? [...s.error_log_summary, resultData.sandbox_error]
                                    : s.error_log_summary
                            }
                            : s
                    )
                );
            }
        } catch (e) {
            console.error(e);
        } finally {
            setManagerLoading(false);
        }
    };

    const handleGenerateBoilerplate = async (pluginId: string, lang: string) => {
        const res = await fetch(`/api/plugin/sdk/boilerplate?plugin_id=${pluginId}&language=${lang}`);
        if (res.ok) {
            return await res.json();
        }
        throw new Error("Boilerplate extraction failed.");
    };

    const activeGrantedCapabilities = Array.from(
        new Set(
            snapshots
                .filter((s) => s.runtime_state === "ACTIVE")
                .flatMap((s) => s.granted_capabilities)
        )
    );

    return (
        <div className="min-h-screen bg-zinc-950 text-zinc-100 p-8">

            {/* Page Header */}
            <div className="flex flex-col md:flex-row justify-between items-start gap-4 border-b border-zinc-900 pb-6 mb-8">
                <div>
                    <span className="bg-teal-900/30 text-teal-400 text-[10px] font-black uppercase px-2.5 py-1 rounded-full border border-teal-505/20">
                        Secure Third-Party Sandbox & Developer Registry
                    </span>
                    <h1 className="text-2xl font-bold tracking-tight text-white mt-2 flex items-center gap-2">
                        <Cpu className="h-6 w-6 text-teal-400" />
                        <span>Plugin SDK & Extensions Platform</span>
                    </h1>
                    <p className="text-zinc-500 text-xs mt-1">
                        Build and install sandboxed broker connectors, chart overlays, and trade analytics modules.
                    </p>
                </div>

                <button
                    onClick={fetchMarketplace}
                    disabled={loading}
                    className="text-zinc-550 border border-zinc-900 hover:border-zinc-800 bg-zinc-950/40 p-2 rounded-xl transition-all"
                >
                    <RefreshCw className={`h-4.5 w-4.5 ${loading ? "animate-spin" : ""}`} />
                </button>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

                {/* Main section: Marketplace Discovery & SDK Generator - 2 Columns */}
                <div className="lg:col-span-2 space-y-6">

                    <PluginMarketplace
                        catalog={catalog}
                        onInstall={handleInstall}
                        installedIds={snapshots.map((s) => s.plugin_id)}
                    />

                    <DeveloperPortal onGenerateBoilerplate={handleGenerateBoilerplate} />

                </div>

                {/* Sidebar: Snaps Audit monitors & capability permissions graphs */}
                <div className="space-y-6">

                    <PluginManager
                        snapshots={snapshots}
                        onToggle={handleToggle}
                        onSimulateRun={handleSimulateRun}
                        loading={managerLoading}
                    />

                    <CapabilityViewer grantedCapabilities={activeGrantedCapabilities} />

                </div>

            </div>

        </div>
    );
}
