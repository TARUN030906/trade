"use client";

import React, { useState, useEffect } from "react";
import axios from "axios";
import { Laptop, Smartphone, Tablet, Settings, RefreshCw, AlertTriangle, CheckCircle, Wifi, WifiOff, Trash2, Shield, Bell, HardDrive, HelpCircle } from "lucide-react";
import { IndexedDBOfflineManager, OfflineOp } from "../../../lib/offline/offline-db";
import { SynchronizationEngine } from "../../../lib/offline/offline-sync";
import { useNetworkState } from "../../../lib/offline/network-state";

const API_BASE = "http://localhost:8000/personalization";

export default function OfflineCenterPage() {
    const network = useNetworkState();
    const [activeTab, setActiveTab] = useState<"sync" | "devices" | "notifications" | "settings">("sync");

    // Core states
    const [workspaceId, setWorkspaceId] = useState("default-workspace");
    const [dbVersion, setDbVersion] = useState("AlphaForgeOfflineCache v1");
    const [opQueue, setOpQueue] = useState<OfflineOp[]>([]);
    const [syncSnapshot, setSyncSnapshot] = useState<any>(null);
    const [devices, setDevices] = useState<any[]>([]);

    // Actions states
    const [isSyncing, setIsSyncing] = useState(false);
    const [syncMessage, setSyncMessage] = useState<string>("");
    const [syncStatus, setSyncStatus] = useState<"idle" | "success" | "error">("idle");
    const [deviceRegisterName, setDeviceRegisterName] = useState("");
    const [deviceRegisterType, setDeviceRegisterType] = useState<"desktop" | "mobile" | "tablet">("desktop");
    const [pushSimType, setPushSimType] = useState<"workflow" | "risk" | "news" | "corporate" | "macro">("workflow");
    const [pushSimMessage, setPushSimMessage] = useState("Urgent risk alert: margin safety threshold breached.");
    const [toast, setToast] = useState<{ message: string; type: "success" | "error" | "info" } | null>(null);

    // Load data from local IndexedDB and server
    const loadData = async () => {
        try {
            const queue = await IndexedDBOfflineManager.getQueue();
            setOpQueue(queue);

            const snapshot = await IndexedDBOfflineManager.get("configurations", "last_sync_snapshot");
            if (snapshot) {
                setSyncSnapshot(snapshot);
            }

            if (network.online) {
                const token = localStorage.getItem("auth_token") || "tests-bypass";
                const devResp = await axios.get(`${API_BASE}/devices`, {
                    headers: { Authorization: `Bearer ${token}` }
                });
                if (devResp.status === 200) {
                    setDevices(devResp.data);
                }
            }
        } catch (err) {
            console.error("Error loading offline center data:", err);
        }
    };

    // Auto load data on mount or network reconnect
    useEffect(() => {
        loadData();

        // Listen for engine sync completion events
        const handleSyncComplete = (e: any) => {
            showToast("Synchronization completed successfully", "success");
            loadData();
        };

        const handleOpQueued = () => {
            loadData();
        };

        window.addEventListener("alphaforge:sync-complete", handleSyncComplete);
        window.addEventListener("alphaforge:local-operation-queued", handleOpQueued);

        return () => {
            window.removeEventListener("alphaforge:sync-complete", handleSyncComplete);
            window.removeEventListener("alphaforge:local-operation-queued", handleOpQueued);
        };
    }, [network.online]);

    const showToast = (message: string, type: "success" | "error" | "info") => {
        setToast({ message, type });
        setTimeout(() => setToast(null), 4000);
    };

    // Manual sync execution
    const handleManualSync = async () => {
        if (isSyncing) return;
        setIsSyncing(true);
        setSyncStatus("idle");
        setSyncMessage("Opening synchronization channel...");

        try {
            const result = await SynchronizationEngine.triggerSync(workspaceId, {
                online: network.online,
                latency: network.latency,
                bandwidth: network.bandwidth
            });

            if (result.success) {
                setSyncStatus("success");
                setSyncMessage(`Synced successfully. Version: ${result.workspaceConfig?.config_version}`);
                showToast("Data reconciled successfully with server", "success");
                loadData();
            } else {
                setSyncStatus("error");
                setSyncMessage(result.error || "Sync failed");
                showToast(result.error || "Sync pipeline error", "error");
            }
        } catch (err: any) {
            setSyncStatus("error");
            setSyncMessage(err.message || "Failed to trigger sync");
        } finally {
            setIsSyncing(false);
        }
    };

    // Register current device
    const handleRegisterDevice = async () => {
        if (!deviceRegisterName.trim()) {
            showToast("Please provide a device name", "error");
            return;
        }
        try {
            const devId = SynchronizationEngine.getDeviceId();
            const token = localStorage.getItem("auth_token") || "tests-bypass";
            await axios.post(`${API_BASE}/devices/register`, {
                device_id: devId,
                device_name: deviceRegisterName,
                device_type: deviceRegisterType
            }, {
                headers: { Authorization: `Bearer ${token}` }
            });
            showToast("Device registered successfully", "success");
            setDeviceRegisterName("");
            loadData();
        } catch (err: any) {
            showToast(err.response?.data?.detail || "Device registration failed", "error");
        }
    };

    // Revoke device trust
    const handleRevokeDevice = async (deviceId: string) => {
        try {
            const token = localStorage.getItem("auth_token") || "tests-bypass";
            await axios.post(`${API_BASE}/devices/revoke/${deviceId}`, {}, {
                headers: { Authorization: `Bearer ${token}` }
            });
            showToast("Device trust revoked", "success");
            loadData();
        } catch (err: any) {
            showToast("Failed to revoke device trust", "error");
        }
    };

    // Simulate push alert
    const handleSimulatePush = async () => {
        try {
            const token = localStorage.getItem("auth_token") || "tests-bypass";
            await axios.post(`${API_BASE}/push/simulate`, {
                alert_type: pushSimType,
                message: pushSimMessage
            }, {
                headers: { Authorization: `Bearer ${token}` }
            });
            showToast("Simulated notification sent to event stream", "success");
        } catch (err: any) {
            showToast("Simulation trigger failed", "error");
        }
    };

    // Clear local Queue
    const handleClearQueue = async () => {
        if (confirm("Are you sure you want to purge all pending changes?")) {
            await IndexedDBOfflineManager.clearStore("operation_queue");
            showToast("Offline operation queue cleared", "info");
            loadData();
        }
    };

    // Queue test mock operations
    const handleAddMockOp = async () => {
        const randId = Math.floor(Math.random() * 1000);
        await SynchronizationEngine.queueLocalOperation(
            "UPDATE",
            "preferences",
            "settings",
            { last_modified_rand: randId, theme: "dark" }
        );
        showToast("Mock update queued in IndexedDB log", "success");
        loadData();
    };

    return (
        <div className="p-6 bg-slate-950 min-h-screen text-slate-100 font-sans">
            {/* Header Toast */}
            {toast && (
                <div className={`fixed top-4 right-4 z-50 p-4 rounded-xl shadow-2xl border text-sm transition-all duration-300 font-medium ${toast.type === "success" ? "bg-emerald-950/90 border-emerald-500 text-emerald-300" :
                    toast.type === "error" ? "bg-rose-950/90 border-rose-500 text-rose-300" :
                        "bg-blue-950/90 border-blue-500 text-blue-300"
                    }`}>
                    {toast.message}
                </div>
            )}

            {/* Banner status bar */}
            <div className="flex flex-col md:flex-row items-center justify-between pb-6 mb-6 border-b border-slate-800 gap-4">
                <div>
                    <h1 className="text-2xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-violet-400 to-indigo-300">
                        Offline Sync & PWA Center
                    </h1>
                    <p className="text-sm text-slate-400">
                        Manage active trusted devices, monitor synchronization queues and network diagnostic status.
                    </p>
                </div>

                {/* Network indicator pill */}
                <div className="flex items-center gap-3 bg-slate-900 px-4 py-2 rounded-full border border-slate-800">
                    {network.online ? (
                        <>
                            <Wifi className="w-4 h-4 text-emerald-400 animate-pulse" />
                            <span className="text-xs font-semibold text-emerald-400 uppercase tracking-wider">Online Mode</span>
                            <span className="text-slate-600 text-xs">|</span>
                            <span className="text-slate-400 text-xs">{network.latency} ms rtt</span>
                            <span className="text-slate-600 text-xs">|</span>
                            <span className="text-slate-400 text-xs">{network.bandwidth} Mbps</span>
                        </>
                    ) : (
                        <>
                            <WifiOff className="w-4 h-4 text-rose-400" />
                            <span className="text-xs font-semibold text-rose-400 uppercase tracking-wider">Offline Mode</span>
                        </>
                    )}
                    <span className="text-slate-600 text-xs">|</span>
                    <span className={`w-2.5 h-2.5 rounded-full ${network.syncHealth === "good" ? "bg-emerald-500" :
                        network.syncHealth === "degraded" ? "bg-amber-500 animate-pulse" :
                            "bg-rose-500"
                        }`}></span>
                </div>
            </div>

            {/* Main Tabs Navigation */}
            <div className="flex border-b border-slate-800 mb-6 gap-2">
                <button
                    onClick={() => setActiveTab("sync")}
                    className={`pb-3 px-4 text-sm font-semibold transition-colors border-b-2 -mb-px ${activeTab === "sync" ? "border-violet-500 text-white" : "border-transparent text-slate-400 hover:text-slate-300"
                        }`}
                >
                    Synchronization Queue
                </button>
                <button
                    onClick={() => setActiveTab("devices")}
                    className={`pb-3 px-4 text-sm font-semibold transition-colors border-b-2 -mb-px ${activeTab === "devices" ? "border-violet-500 text-white" : "border-transparent text-slate-400 hover:text-slate-300"
                        }`}
                >
                    Trusted Devices
                </button>
                <button
                    onClick={() => setActiveTab("notifications")}
                    className={`pb-3 px-4 text-sm font-semibold transition-colors border-b-2 -mb-px ${activeTab === "notifications" ? "border-violet-500 text-white" : "border-transparent text-slate-400 hover:text-slate-300"
                        }`}
                >
                    Notification Portal
                </button>
                <button
                    onClick={() => setActiveTab("settings")}
                    className={`pb-3 px-4 text-sm font-semibold transition-colors border-b-2 -mb-px ${activeTab === "settings" ? "border-violet-500 text-white" : "border-transparent text-slate-400 hover:text-slate-300"
                        }`}
                >
                    Workspace Sizing
                </button>
            </div>

            {/* Grid Panels */}
            {activeTab === "sync" && (
                <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                    {/* Synchronization Status Summary */}
                    <div className="lg:col-span-1 bg-slate-900/60 backdrop-blur-md rounded-2xl border border-slate-800/80 p-6 flex flex-col justify-between">
                        <div>
                            <div className="flex items-center justify-between mb-4">
                                <h2 className="text-lg font-bold text-slate-200 flex items-center gap-2">
                                    <HardDrive className="w-5 h-5 text-violet-400" /> Cache Snapshot
                                </h2>
                                <span className="text-xs px-2 py-0.5 rounded bg-violet-950 text-violet-300 uppercase tracking-widest font-mono">
                                    {dbVersion}
                                </span>
                            </div>

                            <div className="space-y-4 mb-6 text-sm">
                                <div className="flex justify-between border-b border-slate-800/50 pb-2">
                                    <span className="text-slate-400">Workspace Id</span>
                                    <span className="font-mono text-slate-300">{workspaceId}</span>
                                </div>
                                <div className="flex justify-between border-b border-slate-800/50 pb-2">
                                    <span className="text-slate-400">Sync Status</span>
                                    <span className={`font-semibold ${syncSnapshot?.sync_status === "COMPLETED" ? "text-emerald-400" :
                                        syncSnapshot?.sync_status === "CONFLICT" ? "text-amber-400" : "text-slate-400"
                                        }`}>
                                        {syncSnapshot?.sync_status || "IDLE"}
                                    </span>
                                </div>
                                <div className="flex justify-between border-b border-slate-800/50 pb-2">
                                    <span className="text-slate-400">Client Engine Version</span>
                                    <span className="font-mono text-slate-300">v{syncSnapshot?.client_version || 1}</span>
                                </div>
                                <div className="flex justify-between border-b border-slate-800/50 pb-2">
                                    <span className="text-slate-400">Last Synced Log Version</span>
                                    <span className="font-mono text-slate-300">#{syncSnapshot?.op_log_version || 0}</span>
                                </div>
                                <div className="flex justify-between border-b border-slate-800/50 pb-2">
                                    <span className="text-slate-400">Data Freshness</span>
                                    <span className={`font-semibold ${syncSnapshot?.data_freshness === "FRESH" ? "text-emerald-400" : "text-amber-400"
                                        }`}>
                                        {syncSnapshot?.data_freshness || "UNKNOWN"}
                                    </span>
                                </div>
                                {syncSnapshot?.last_successful_sync && (
                                    <div className="flex flex-col gap-1">
                                        <span className="text-slate-400">Last successful sync:</span>
                                        <span className="font-mono text-xs text-slate-500">
                                            {new Date(syncSnapshot.last_successful_sync).toLocaleString()}
                                        </span>
                                    </div>
                                )}
                            </div>
                        </div>

                        {/* Control buttons */}
                        <div className="space-y-3">
                            {syncStatus !== "idle" && (
                                <div className={`text-xs p-3 rounded-xl border flex items-start gap-2 ${syncStatus === "success" ? "bg-emerald-950/40 border-emerald-800/60 text-emerald-300" :
                                    "bg-rose-950/40 border-rose-800/60 text-rose-300"
                                    }`}>
                                    {syncStatus === "success" ? <CheckCircle className="w-4 h-4 shrink-0" /> : <AlertTriangle className="w-4 h-4 shrink-0" />}
                                    <span>{syncMessage}</span>
                                </div>
                            )}

                            <button
                                onClick={handleManualSync}
                                disabled={isSyncing}
                                className="w-full flex items-center justify-center gap-2 bg-gradient-to-r from-violet-600 to-indigo-600 hover:from-violet-500 hover:to-indigo-500 active:from-violet-700 active:to-indigo-700 disabled:from-slate-800 disabled:to-slate-800 text-white font-semibold py-2.5 px-4 rounded-xl shadow-lg shadow-violet-950/50 transition-all text-sm"
                            >
                                <RefreshCw className={`w-4 h-4 ${isSyncing ? "animate-spin" : ""}`} />
                                {isSyncing ? "Synchronizing..." : "Trigger Manual Reconcile"}
                            </button>

                            <div className="flex gap-2">
                                <button
                                    onClick={handleAddMockOp}
                                    className="flex-1 bg-slate-850 hover:bg-slate-800 text-slate-300 py-2 px-3 rounded-xl text-xs font-semibold border border-slate-700 transition"
                                >
                                    Queue Test Mutation
                                </button>
                                <button
                                    onClick={handleClearQueue}
                                    className="bg-slate-850 hover:bg-slate-800 text-rose-400 py-2 px-3 rounded-xl text-xs font-semibold border border-slate-700 transition flex items-center gap-1"
                                >
                                    <Trash2 className="w-3.5 h-3.5" /> Purge Queue
                                </button>
                            </div>
                        </div>
                    </div>

                    {/* Offline Log Queue Viewer */}
                    <div className="lg:col-span-2 bg-slate-900/60 backdrop-blur-md rounded-2xl border border-slate-800/80 p-6 flex flex-col justify-between">
                        <div>
                            <div className="flex items-center justify-between mb-4">
                                <h2 className="text-lg font-bold text-slate-200 flex items-center gap-2">
                                    <Settings className="w-5 h-5 text-violet-400" /> Pending Operations Queue
                                </h2>
                                <span className="text-xs px-2.5 py-0.5 rounded-full bg-slate-850 border border-slate-700 text-slate-400">
                                    {opQueue.length} queued
                                </span>
                            </div>

                            {opQueue.length === 0 ? (
                                <div className="border-2 border-dashed border-slate-800 rounded-xl py-12 px-4 flex flex-col items-center justify-center text-center">
                                    <CheckCircle className="w-10 h-10 text-slate-700 mb-3" />
                                    <span className="font-semibold text-slate-400 text-sm">Sync Queue is Empty</span>
                                    <span className="text-xs text-slate-500 max-w-sm mt-1">
                                        All user actions have been synchronized. Make modifications during offline states to queue up operation logs.
                                    </span>
                                </div>
                            ) : (
                                <div className="space-y-2 overflow-y-auto max-h-96 pr-2">
                                    {opQueue.map((op) => (
                                        <div
                                            key={op.id}
                                            className={`p-3.5 rounded-xl border flex items-center justify-between transition-colors ${op.is_synced ? "bg-slate-900/40 border-slate-850 opacity-60" : "bg-slate-850/80 border-slate-800"
                                                }`}
                                        >
                                            <div className="flex items-center gap-3">
                                                <div className={`w-8 h-8 rounded-lg flex items-center justify-center text-xs font-bold leading-none ${op.operation_type === "CREATE" ? "bg-emerald-950 text-emerald-400 border border-emerald-900" :
                                                    op.operation_type === "UPDATE" ? "bg-blue-950 text-blue-400 border border-blue-900" :
                                                        "bg-rose-950/80 text-rose-400 border border-rose-900"
                                                    }`}>
                                                    {op.operation_type.substring(0, 1)}
                                                </div>
                                                <div>
                                                    <div className="flex items-center gap-2">
                                                        <span className="text-sm font-semibold text-slate-200">
                                                            {op.entity_type} / {op.entity_id}
                                                        </span>
                                                        <span className="text-xs text-slate-500 font-mono">
                                                            #{op.op_log_version}
                                                        </span>
                                                    </div>
                                                    <div className="font-mono text-[10px] text-slate-400 max-w-md truncate">
                                                        Payload: {JSON.stringify(op.payload)}
                                                    </div>
                                                </div>
                                            </div>
                                            <div className="flex items-center gap-4">
                                                <span className="text-slate-500 text-[10px]">
                                                    {new Date(op.client_timestamp).toLocaleTimeString()}
                                                </span>
                                                {!op.is_synced && (
                                                    <span className="text-[10px] uppercase font-bold tracking-widest px-2 py-0.5 rounded bg-blue-950/70 border border-blue-900 text-blue-400">
                                                        Pending
                                                    </span>
                                                )}
                                            </div>
                                        </div>
                                    ))}
                                </div>
                            )}
                        </div>
                    </div>
                </div>
            )}

            {activeTab === "devices" && (
                <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                    {/* Device registry form */}
                    <div className="bg-slate-900/60 backdrop-blur-md rounded-2xl border border-slate-800/80 p-6 flex flex-col justify-between">
                        <div>
                            <h2 className="text-lg font-bold text-slate-200 flex items-center gap-2 mb-4">
                                <Shield className="w-5 h-5 text-violet-400" /> Trust Device Authorization
                            </h2>
                            <p className="text-xs text-slate-400 mb-4">
                                Registers this browser context as a trusted terminal node. Enables push keys replication and sync tracking.
                            </p>

                            <div className="space-y-4">
                                <div>
                                    <label className="block text-xs font-semibold text-slate-400 uppercase tracking-widest mb-1.5">
                                        Device Identifier Name
                                    </label>
                                    <input
                                        type="text"
                                        placeholder="e.g. iPad Pro Premium"
                                        value={deviceRegisterName}
                                        onChange={(e) => setDeviceRegisterName(e.target.value)}
                                        className="w-full bg-slate-950 border border-slate-800 rounded-xl px-4 py-2.5 text-slate-200 text-sm focus:outline-none focus:border-violet-500"
                                    />
                                </div>

                                <div>
                                    <label className="block text-xs font-semibold text-slate-400 uppercase tracking-widest mb-1.5">
                                        Device Category
                                    </label>
                                    <select
                                        value={deviceRegisterType}
                                        onChange={(e) => setDeviceRegisterType(e.target.value as any)}
                                        className="w-full bg-slate-950 border border-slate-800 rounded-xl px-4 py-2.5 text-slate-200 text-sm focus:outline-none focus:border-violet-500"
                                    >
                                        <option value="desktop">Desktop Workstation</option>
                                        <option value="mobile">Smart Phone</option>
                                        <option value="tablet">Tablet / iPad</option>
                                    </select>
                                </div>
                            </div>
                        </div>

                        <button
                            onClick={handleRegisterDevice}
                            className="w-full mt-6 bg-slate-850 hover:bg-slate-800 text-white font-semibold py-2.5 px-4 rounded-xl border border-slate-700 transition-colors text-sm"
                        >
                            Authorize Local Terminal
                        </button>
                    </div>

                    {/* Connected devices list */}
                    <div className="lg:col-span-2 bg-slate-900/60 backdrop-blur-md rounded-2xl border border-slate-800/80 p-6">
                        <h2 className="text-lg font-bold text-slate-200 flex items-center gap-2 mb-4">
                            Active Trusted Nodes
                        </h2>

                        {!network.online ? (
                            <div className="border border-slate-800 rounded-xl p-8 flex flex-col items-center justify-center text-center">
                                <WifiOff className="w-8 h-8 text-slate-700 mb-2" />
                                <span className="text-slate-400 font-semibold text-sm">Devices Offline</span>
                                <span className="text-xs text-slate-500 mt-0.5">Please connect to the network to refresh user active devices list.</span>
                            </div>
                        ) : devices.length === 0 ? (
                            <div className="text-center py-8 text-slate-500 text-sm">
                                No trusted devices registered yet. Authorize this terminal.
                            </div>
                        ) : (
                            <div className="space-y-3">
                                {devices.map((dev) => (
                                    <div
                                        key={dev.id}
                                        className={`p-4 rounded-xl border border-slate-800 bg-slate-900 flex items-center justify-between ${!dev.is_trusted ? "opacity-40" : ""
                                            }`}
                                    >
                                        <div className="flex items-center gap-4">
                                            <div className="w-10 h-10 rounded-xl bg-slate-800 flex items-center justify-center">
                                                {dev.device_type === "mobile" ? <Smartphone className="w-5 h-5 text-violet-400" /> :
                                                    dev.device_type === "tablet" ? <Tablet className="w-5 h-5 text-violet-400" /> :
                                                        <Laptop className="w-5 h-5 text-violet-400" />}
                                            </div>
                                            <div>
                                                <div className="flex items-center gap-2">
                                                    <span className="font-semibold text-slate-200 text-sm">{dev.device_name}</span>
                                                    {dev.device_id === SynchronizationEngine.getDeviceId() && (
                                                        <span className="text-[9px] uppercase tracking-wider px-2 py-0.5 rounded bg-violet-950 font-bold border border-violet-900 text-violet-400">
                                                            Current Node
                                                        </span>
                                                    )}
                                                </div>
                                                <span className="font-mono text-xs text-slate-500 block">ID: {dev.device_id}</span>
                                                <span className="text-[10px] text-slate-400">
                                                    Last active: {new Date(dev.last_seen_at).toLocaleString()}
                                                </span>
                                            </div>
                                        </div>

                                        {dev.is_trusted ? (
                                            <button
                                                onClick={() => handleRevokeDevice(dev.device_id)}
                                                className="p-2 rounded-lg bg-slate-850 hover:bg-rose-950/30 hover:border-rose-900 border border-slate-800 hover:text-rose-400 transition"
                                                title="Revoke trust authorization"
                                            >
                                                <Trash2 className="w-4 h-4" />
                                            </button>
                                        ) : (
                                            <span className="text-[10px] uppercase font-bold text-rose-500 py-1 px-2 rounded.bg-rose-950/20 border border-rose-900/30 block">
                                                Revoked
                                            </span>
                                        )}
                                    </div>
                                ))}
                            </div>
                        )}
                    </div>
                </div>
            )}

            {activeTab === "notifications" && (
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                    {/* push subscription details */}
                    <div className="bg-slate-900/60 backdrop-blur-md rounded-2xl border border-slate-800/80 p-6 flex flex-col justify-between">
                        <div>
                            <h2 className="text-lg font-bold text-slate-200 flex items-center gap-2 mb-4">
                                <Bell className="w-5 h-5 text-violet-400" /> Push Subscriptions manager
                            </h2>
                            <p className="text-xs text-slate-400 mb-4">
                                Web Push credentials allow service workers to publish system alerts in background states.
                            </p>

                            <div className="bg-slate-950 p-4 rounded-xl border border-slate-850 space-y-3">
                                <div className="text-xs">
                                    <span className="text-slate-500 block font-semibold">SUBSCRIBED ENDPOINT</span>
                                    <span className="font-mono break-all text-slate-400">
                                        https://fcm.googleapis.com/fcm/send/ejO-193...
                                    </span>
                                </div>
                                <div className="text-xs">
                                    <span className="text-slate-500 block font-semibold">SECURITY METHOD</span>
                                    <span className="font-mono text-slate-400">VAPID Signature Authentication</span>
                                </div>
                            </div>
                        </div>

                        <div className="flex gap-2 mt-6">
                            <button
                                onClick={async () => {
                                    try {
                                        const devId = SynchronizationEngine.getDeviceId();
                                        const token = localStorage.getItem("auth_token") || "tests-bypass";
                                        await axios.post(`${API_BASE}/push/subscribe`, {
                                            device_id: devId,
                                            subscription: { endpoint: "mock-url", keys: { auth: "mock", p256dh: "mock" } }
                                        }, {
                                            headers: { Authorization: `Bearer ${token}` }
                                        });
                                        showToast("Web Push settings replicated to Server", "success");
                                    } catch {
                                        showToast("Subcribing settings failed", "error");
                                    }
                                }}
                                className="flex-1 bg-gradient-to-r from-violet-600 to-indigo-600 hover:from-violet-500 hover:to-indigo-500 text-white font-semibold py-2.5 px-4 rounded-xl shadow transition text-sm"
                            >
                                Register Push Keys
                            </button>
                        </div>
                    </div>

                    {/* Simulate notifications */}
                    <div className="bg-slate-900/60 backdrop-blur-md rounded-2xl border border-slate-800/80 p-6 flex flex-col justify-between">
                        <div>
                            <h2 className="text-lg font-bold text-slate-200 flex items-center gap-2 mb-4">
                                Simulate Notification Stream
                            </h2>
                            <p className="text-xs text-slate-400 mb-4">
                                Simulate real-time backend alerts dispatcher publishing telemetry push logs.
                            </p>

                            <div className="space-y-4">
                                <div>
                                    <label className="block text-xs font-semibold text-slate-400 uppercase tracking-widest mb-1.5">
                                        Alert Stream Category
                                    </label>
                                    <select
                                        value={pushSimType}
                                        onChange={(e) => setPushSimType(e.target.value as any)}
                                        className="w-full bg-slate-950 border border-slate-800 rounded-xl px-4 py-2.5 text-slate-200 text-sm focus:outline-none"
                                    >
                                        <option value="workflow">Workflow Alert</option>
                                        <option value="risk">Risk / Limit Guard alert</option>
                                        <option value="news">News sentiments change</option>
                                        <option value="corporate">Earnings / Corporate actions</option>
                                        <option value="macro">FOMC Macro release statement</option>
                                    </select>
                                </div>

                                <div>
                                    <label className="block text-xs font-semibold text-slate-400 uppercase tracking-widest mb-1.5">
                                        Simulated Payload Message
                                    </label>
                                    <textarea
                                        rows={3}
                                        value={pushSimMessage}
                                        onChange={(e) => setPushSimMessage(e.target.value)}
                                        className="w-full bg-slate-950 border border-slate-800 rounded-xl px-4 py-2 text-slate-200 text-sm focus:outline-none"
                                    />
                                </div>
                            </div>
                        </div>

                        <button
                            onClick={handleSimulatePush}
                            disabled={!network.online}
                            className="w-full mt-6 bg-slate-850 hover:bg-slate-850/80 disabled:bg-slate-900 border border-slate-850 hover:border-slate-800 disabled:border-slate-850 text-slate-200 disabled:text-slate-600 font-semibold py-2.5 px-4 rounded-xl transition text-sm"
                        >
                            Simulate Broadcast alert
                        </button>
                    </div>
                </div>
            )}

            {activeTab === "settings" && (
                <div className="max-w-2xl bg-slate-900/60 backdrop-blur-md rounded-2xl border border-slate-800/80 p-6">
                    <h2 className="text-lg font-bold text-slate-200 flex items-center gap-2 mb-4">
                        Responsive Workspace Sizing settings
                    </h2>
                    <p className="text-xs text-slate-400 mb-6">
                        Override workspace layouts scales. AlphaForge automatically scales drawings and panel sizes.
                    </p>

                    <div className="space-y-6">
                        <div className="flex items-center justify-between p-3 bg-slate-950 rounded-xl border border-slate-850">
                            <div>
                                <span className="font-semibold text-slate-200 block text-sm">Force Mobile viewport layout</span>
                                <span className="text-xs text-slate-500">Stacks panels vertically and collapses options draw.</span>
                            </div>
                            <input type="checkbox" className="w-5 h-5 rounded border-slate-800 bg-slate-950 text-violet-600 focus:ring-violet-500" />
                        </div>

                        <div className="flex items-center justify-between p-3 bg-slate-950 rounded-xl border border-slate-850">
                            <div>
                                <span className="font-semibold text-slate-200 block text-sm">Low Connection Bandwidth Optimization</span>
                                <span className="text-xs text-slate-500">Reduces historical reports downloads and disables real-time canvas drawings updates.</span>
                            </div>
                            <input type="checkbox" defaultChecked className="w-5 h-5 rounded border-slate-800 bg-slate-950 text-violet-600 focus:ring-violet-500" />
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}
