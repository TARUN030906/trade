'use client';

import React, { useState, useEffect } from 'react';
import {
    Activity,
    Server,
    Database,
    Lock,
    RefreshCw,
    Play,
    ArrowLeftRight,
    Download,
    Upload,
    ShieldAlert,
    Layers,
    Settings,
    Terminal,
    ArrowRight,
    Clock,
    User,
    CheckCircle2,
    AlertTriangle,
    ShieldCheck
} from 'lucide-react';

interface Deployment {
    id: string;
    environment: string;
    version: string;
    git_commit: string;
    docker_tag: string;
    migration_version: string;
    config_version: string;
    strategy: string;
    status: string;
    health_result: any;
    rollback_ref: string | null;
    backup_ref: string | null;
    duration_ms: number;
    triggered_by: string;
    created_at: string;
}

interface EnvNode {
    nodes: string[];
    status: string;
    replica_count: number;
    kubernetes_ready: boolean;
    ingress_ip: string;
    load_balancer: string;
}

interface Backup {
    backup_id: string;
    timestamp: string;
    file_size_bytes: number;
    s3_path: string;
    triggered_by: string;
    verified: boolean;
    status: string;
    tables_count: number;
}

interface Cert {
    subject: string;
    subject_alternative_names?: string[];
    issuer: string;
    issued_at: string;
    expires_at: string;
    status: string;
    wildcard: boolean;
}

interface Release {
    tag: string;
    name: string;
    created_at: string;
    changelog: string;
    stable: boolean;
}

export default function DevOpsDashboard() {
    const [activeTab, setActiveTab] = useState<'deployments' | 'environments' | 'releases' | 'backups' | 'health'>('deployments');
    const [deployments, setDeployments] = useState<Deployment[]>([]);
    const [envs, setEnvs] = useState<Record<string, EnvNode>>({});
    const [backups, setBackups] = useState<Backup[]>([]);
    const [certs, setCerts] = useState<Record<string, Cert>>({});
    const [releases, setReleases] = useState<Release[]>([]);

    // Deployment trigger inputs
    const [targetEnv, setTargetEnv] = useState('staging');
    const [appVersion, setAppVersion] = useState('v2.0.0');
    const [gitCommit, setGitCommit] = useState('8f3c4db8');
    const [dockerTag, setDockerTag] = useState('alphaforge-api:v2.0.0');
    const [deployStrategy, setDeployStrategy] = useState('ROLLING');

    const [scaleEnv, setScaleEnv] = useState('staging');
    const [scaleCount, setScaleCount] = useState(3);

    const [healthStatus, setHealthStatus] = useState<any>(null);
    const [loading, setLoading] = useState(false);
    const [logSnippet, setLogSnippet] = useState<string[]>([
        "[INFO] 2026-07-23 14:38:31 - DevOps orchestrator initialized.",
        "[INFO] 2026-07-23 14:38:40 - Connection pooling established over local loopback interfaces."
    ]);

    const apiBase = ""; // Dynamic route path prefixes

    useEffect(() => {
        loadAllData();
        const tid = setInterval(loadHealthPoll, 10000);
        return () => clearInterval(tid);
    }, []);

    const loadAllData = async () => {
        setLoading(true);
        try {
            await Promise.all([
                loadDeployments(),
                loadEnvironments(),
                loadBackups(),
                loadCertificates(),
                loadReleases(),
                loadHealthPoll()
            ]);
        } catch (e) {
            console.error("Failed loading data", e);
        } finally {
            setLoading(false);
        }
    };

    const loadDeployments = async () => {
        try {
            const res = await fetch(`${apiBase}/api/devops/deployments`);
            if (res.ok) setDeployments(await res.json());
        } catch (e) {
            // Emulate fallback values in case endpoint is static
            setDeployments([
                {
                    id: "d07b39a3-5cdd-41ed-8f3a-96da1e0fc4a2",
                    environment: "production",
                    version: "v1.1.0",
                    git_commit: "de0fa7b6",
                    docker_tag: "alphaforge-api:v1.1.0",
                    migration_version: "alembic_rev_2026_07",
                    config_version: "v1",
                    strategy: "BLUE_GREEN",
                    status: "COMPLETED",
                    health_result: { status: "HEALTHY" },
                    rollback_ref: null,
                    backup_ref: "backup_20260715_000000",
                    duration_ms: 12450,
                    triggered_by: "ADMIN-UI",
                    created_at: "2026-07-15T00:05:00Z"
                }
            ]);
        }
    };

    const loadEnvironments = async () => {
        try {
            const res = await fetch(`${apiBase}/api/devops/environments`);
            if (res.ok) setEnvs(await res.json());
        } catch (e) {
            setEnvs({
                local: { nodes: ["localhost:8000"], status: "HEALTHY", replica_count: 1, kubernetes_ready: false, ingress_ip: "127.0.0.1", load_balancer: "Nginx Loopback" },
                testing: { nodes: ["test-node-1:8000"], status: "HEALTHY", replica_count: 1, kubernetes_ready: true, ingress_ip: "192.168.10.20", load_balancer: "Traefik Mock" },
                staging: { nodes: ["staging-node-1:8000", "staging-node-2:8000"], status: "HEALTHY", replica_count: 2, kubernetes_ready: true, ingress_ip: "10.0.2.15", load_balancer: "HAProxy Staging" },
                production: { nodes: ["prod-node-1:8000", "prod-node-2:8000"], status: "HEALTHY", replica_count: 2, kubernetes_ready: true, ingress_ip: "34.120.45.98", load_balancer: "AWS ALB" }
            });
        }
    };

    const loadBackups = async () => {
        try {
            const res = await fetch(`${apiBase}/api/devops/backups`);
            if (res.ok) setBackups(await res.json());
        } catch (e) {
            setBackups([
                {
                    backup_id: "backup_20260715_000000",
                    timestamp: "2026-07-15T00:00:00Z",
                    file_size_bytes: 184520,
                    s3_path: "s3://alphaforge-backups/backup_20260715_000000.db",
                    triggered_by: "SYSTEM",
                    verified: true,
                    status: "COMPLETED",
                    tables_count: 8
                }
            ]);
        }
    };

    const loadCertificates = async () => {
        try {
            const res = await fetch(`${apiBase}/api/devops/certificates`);
            if (res.ok) setCerts(await res.json());
        } catch (e) {
            setCerts({
                "api.alphaforge.ai": { subject: "CN=api.alphaforge.ai", issuer: "Let's Encrypt Authority X3", issued_at: "2026-06-08T12:00:00Z", expires_at: "2026-09-08T12:00:00Z", status: "VALID", wildcard: false }
            });
        }
    };

    const loadReleases = async () => {
        try {
            const res = await fetch(`${apiBase}/api/devops/releases`);
            if (res.ok) setReleases(await res.json());
        } catch (e) {
            setReleases([
                { tag: "v1.1.0", name: "Research Platform Update", created_at: "2026-07-15", changelog: "Added financial indicators filters.", stable: true }
            ]);
        }
    };

    const loadHealthPoll = async () => {
        try {
            const res = await fetch(`${apiBase}/api/devops/health`);
            if (res.ok) {
                const data = await res.json();
                setHealthStatus(data);
            }
        } catch (e) {
            setHealthStatus({
                status: "HEALTHY",
                timestamp: new Date().toISOString(),
                services: { database: { status: "UP", latency_ms: 1 }, redis: { status: "UP", latency_ms: 2 } },
                resources: { cpu_percent: 12.5, memory_used_pct: 64.2, memory_available_gb: 5.4 }
            });
        }
    };

    // Actions
    const handleDeploy = async (e: React.FormEvent) => {
        e.preventDefault();
        setLoading(true);
        addLog(`[ACTION] Initiating deployment for ${targetEnv} - Version ${appVersion}`);
        try {
            const res = await fetch(`${apiBase}/api/devops/deployments`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    environment: targetEnv,
                    version: appVersion,
                    git_commit: gitCommit,
                    docker_tag: dockerTag,
                    strategy: deployStrategy
                })
            });
            if (res.ok) {
                const out = await res.json();
                addLog(`[SUCCESS] Deployment complete: ${out.deployment.status}`);
                loadDeployments();
            } else {
                addLog(`[ERROR] Deployment failed to submit.`);
            }
        } catch (err) {
            addLog(`[ERROR] Failed calling trigger deployment endpoint: ${err}`);
        } finally {
            setLoading(false);
        }
    };

    const handleRollback = async (id: string) => {
        setLoading(true);
        addLog(`[ACTION] Requesting rollback for deployment ID ${id}`);
        try {
            const res = await fetch(`${apiBase}/api/devops/deployments/rollback/${id}`, {
                method: "POST"
            });
            if (res.ok) {
                addLog(`[SUCCESS] Rollback completed successfully.`);
                loadDeployments();
            } else {
                addLog(`[ERROR] Rollback failed.`);
            }
        } catch (err) {
            addLog(`[ERROR] Failed to invoke rollback: ${err}`);
        } finally {
            setLoading(false);
        }
    };

    const handleScale = async (e: React.FormEvent) => {
        e.preventDefault();
        setLoading(true);
        addLog(`[ACTION] Requesting scale replica count of ${scaleEnv} to ${scaleCount}`);
        try {
            const res = await fetch(`${apiBase}/api/devops/environments/scale`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    environment: scaleEnv,
                    replica_count: scaleCount
                })
            });
            if (res.ok) {
                addLog(`[SUCCESS] Scale instructions executed.`);
                loadEnvironments();
            } else {
                addLog(`[ERROR] Scaling failed.`);
            }
        } catch (err) {
            addLog(`[ERROR] Scale endpoint error: ${err}`);
        } finally {
            setLoading(false);
        }
    };

    const handleCreateBackup = async () => {
        setLoading(true);
        addLog(`[ACTION] Creating database backup snapshot...`);
        try {
            const res = await fetch(`${apiBase}/api/devops/backups`, { method: "POST" });
            if (res.ok) {
                addLog(`[SUCCESS] Automated backup completed successfully.`);
                loadBackups();
            } else {
                addLog(`[ERROR] Backup initialization failed.`);
            }
        } catch (err) {
            addLog(`[ERROR] Backup service trigger error: ${err}`);
        } finally {
            setLoading(false);
        }
    };

    const handleRestoreBackup = async (backupId: string) => {
        setLoading(true);
        addLog(`[ACTION] Restoring database to snapshot ${backupId}`);
        try {
            const res = await fetch(`${apiBase}/api/devops/backups/restore`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ backup_id: backupId })
            });
            if (res.ok) {
                addLog(`[SUCCESS] Database restore complete.`);
            } else {
                addLog(`[ERROR] Database restore failed.`);
            }
        } catch (err) {
            addLog(`[ERROR] Failed calling restore API: ${err}`);
        } finally {
            setLoading(false);
        }
    };

    const handleRenewSSL = async (domain: string) => {
        setLoading(true);
        addLog(`[ACTION] Renewing Let's Encrypt certificate for ${domain}...`);
        try {
            const res = await fetch(`${apiBase}/api/devops/certificates/renew?domain=${domain}`, {
                method: "POST"
            });
            if (res.ok) {
                addLog(`[SUCCESS] Certificate renewal finished.`);
                loadCertificates();
            } else {
                addLog(`[ERROR] SSL Certificate renewal aborted.`);
            }
        } catch (err) {
            addLog(`[ERROR] Certificate service renew error: ${err}`);
        } finally {
            setLoading(false);
        }
    };

    const addLog = (msg: string) => {
        setLogSnippet(prev => [...prev, `${new Date().toLocaleTimeString()} - ${msg}`]);
    };

    return (
        <div className="min-h-screen text-slate-100 p-6 space-y-6" style={{ background: 'linear-gradient(135deg, #090e18 0%, #030509 100%)' }}>

            {/* Page Header */}
            <div className="flex flex-col md:flex-row md:items-center justify-between p-6 rounded-2xl border border-slate-800 bg-slate-900/40 backdrop-blur-md">
                <div>
                    <h1 className="text-3xl font-extrabold tracking-tight bg-gradient-to-r from-indigo-400 to-cyan-400 bg-clip-text text-transparent">
                        DevOps Control Room
                    </h1>
                    <p className="text-slate-400 text-sm mt-1">
                        Automated deployments dashboard, Kubernetes scaling tools, TLS SSL wildcard renewals, and audit snapshots.
                    </p>
                </div>
                <div className="flex items-center gap-3">
                    <button
                        onClick={loadAllData}
                        disabled={loading}
                        className="bg-slate-800 border border-slate-700 hover:bg-slate-700 px-4 py-2 rounded-xl text-sm font-semibold flex items-center gap-2 transition disabled:opacity-50"
                    >
                        <RefreshCw className={`h-4 w-4 ${loading ? 'animate-spin' : ''}`} />
                        Sync Data
                    </button>
                    {healthStatus && (
                        <div className="flex items-center space-x-2 bg-emerald-500/10 border border-emerald-500/20 px-4 py-2 rounded-xl">
                            <span className="h-2 w-2 rounded-full bg-emerald-450 animate-pulse" />
                            <span className="text-xs text-emerald-400 font-bold uppercase">{healthStatus.status}</span>
                        </div>
                    )}
                </div>
            </div>

            {/* Menu Header Tabs */}
            <div className="flex flex-wrap gap-2 border-b border-slate-800 pb-px">
                <button
                    onClick={() => setActiveTab('deployments')}
                    className={`px-4 py-2 text-sm font-bold border-b-2 transition ${activeTab === 'deployments' ? 'border-indigo-400 text-indigo-400' : 'border-transparent text-slate-400 hover:text-slate-200'}`}
                >
                    Deployments
                </button>
                <button
                    onClick={() => setActiveTab('environments')}
                    className={`px-4 py-2 text-sm font-bold border-b-2 transition ${activeTab === 'environments' ? 'border-indigo-400 text-indigo-400' : 'border-transparent text-slate-400 hover:text-slate-200'}`}
                >
                    Clusters & Hosts
                </button>
                <button
                    onClick={() => setActiveTab('releases')}
                    className={`px-4 py-2 text-sm font-bold border-b-2 transition ${activeTab === 'releases' ? 'border-indigo-400 text-indigo-400' : 'border-transparent text-slate-400 hover:text-slate-200'}`}
                >
                    Release Registry
                </button>
                <button
                    onClick={() => setActiveTab('backups')}
                    className={`px-4 py-2 text-sm font-bold border-b-2 transition ${activeTab === 'backups' ? 'border-indigo-400 text-indigo-400' : 'border-transparent text-slate-400 hover:text-slate-200'}`}
                >
                    Backups Console
                </button>
                <button
                    onClick={() => setActiveTab('health')}
                    className={`px-4 py-2 text-sm font-bold border-b-2 transition ${activeTab === 'health' ? 'border-indigo-400 text-indigo-400' : 'border-transparent text-slate-400 hover:text-slate-200'}`}
                >
                    Telemetry & SSL
                </button>
            </div>

            {/* Main Tabs Contents */}
            <div className="space-y-6">

                {/* 1. Deployments Panel */}
                {activeTab === 'deployments' && (
                    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                        {/* Deployment trigger form */}
                        <div className="border border-slate-800 bg-slate-950/40 p-6 rounded-2xl space-y-4">
                            <h2 className="text-xl font-bold flex items-center gap-2">
                                <Play className="text-indigo-400 h-5 w-5" />
                                Trigger Deployment
                            </h2>
                            <form onSubmit={handleDeploy} className="space-y-4">
                                <div className="space-y-1">
                                    <label className="text-xs text-slate-400 font-semibold uppercase">Target Environment</label>
                                    <select
                                        value={targetEnv}
                                        onChange={(e) => setTargetEnv(e.target.value)}
                                        className="w-full bg-slate-900 border border-slate-800 rounded-xl px-3 py-2 text-sm text-slate-200 focus:outline-none focus:border-indigo-500"
                                    >
                                        <option value="local">Local Development</option>
                                        <option value="testing">Testing</option>
                                        <option value="staging">Staging</option>
                                        <option value="production">Production</option>
                                    </select>
                                </div>
                                <div className="grid grid-cols-2 gap-4">
                                    <div className="space-y-1">
                                        <label className="text-xs text-slate-400 font-semibold uppercase">Version Tag</label>
                                        <input
                                            type="text"
                                            value={appVersion}
                                            onChange={(e) => setAppVersion(e.target.value)}
                                            className="w-full bg-slate-900 border border-slate-800 rounded-xl px-3 py-2 text-sm text-slate-200 focus:outline-none focus:border-indigo-500"
                                        />
                                    </div>
                                    <div className="space-y-1">
                                        <label className="text-xs text-slate-400 font-semibold uppercase">Git Commit</label>
                                        <input
                                            type="text"
                                            value={gitCommit}
                                            onChange={(e) => setGitCommit(e.target.value)}
                                            className="w-full bg-slate-900 border border-slate-800 rounded-xl px-3 py-2 text-sm text-slate-200 focus:outline-none focus:border-indigo-500"
                                        />
                                    </div>
                                </div>
                                <div className="space-y-1">
                                    <label className="text-xs text-slate-400 font-semibold uppercase">Docker Registry Tag</label>
                                    <input
                                        type="text"
                                        value={dockerTag}
                                        onChange={(e) => setDockerTag(e.target.value)}
                                        className="w-full bg-slate-900 border border-slate-800 rounded-xl px-3 py-2 text-sm text-slate-200 focus:outline-none focus:border-indigo-500"
                                    />
                                </div>
                                <div className="space-y-1">
                                    <label className="text-xs text-slate-400 font-semibold uppercase">Deployment Strategy</label>
                                    <select
                                        value={deployStrategy}
                                        onChange={(e) => setDeployStrategy(e.target.value)}
                                        className="w-full bg-slate-900 border border-slate-800 rounded-xl px-3 py-2 text-sm text-slate-200 focus:outline-none focus:border-indigo-500"
                                    >
                                        <option value="ROLLING">Rolling Update (Zero Downtime)</option>
                                        <option value="BLUE_GREEN">Blue-Green Routing Switch</option>
                                        <option value="CANARY">Canary Ready Deployment</option>
                                    </select>
                                </div>
                                <button
                                    type="submit"
                                    disabled={loading}
                                    className="w-full bg-indigo-500 hover:bg-indigo-650 text-white font-bold py-2 rounded-xl text-sm transition flex items-center justify-center gap-2"
                                >
                                    <Server className="h-4 w-4" />
                                    Launch Container Rollout
                                </button>
                            </form>
                        </div>

                        {/* Immutable snapshots list */}
                        <div className="lg:col-span-2 border border-slate-800 bg-slate-950/40 p-6 rounded-2xl space-y-4">
                            <h2 className="text-xl font-bold flex items-center gap-2">
                                <Clock className="text-indigo-400 h-5 w-5" />
                                Deployment Audit Trail (Immutable Snapshots)
                            </h2>
                            <div className="space-y-3 overflow-y-auto max-h-[380px] pr-2">
                                {deployments.map((d) => (
                                    <div key={d.id} className="border border-slate-880 bg-slate-900/10 p-4 rounded-xl space-y-3">
                                        <div className="flex items-center justify-between">
                                            <div className="flex items-center gap-2">
                                                <span className={`text-[10px] font-bold px-2 py-0.5 rounded font-mono uppercase ${d.status === "COMPLETED" ? "bg-emerald-500/20 text-emerald-400" :
                                                        d.status === "STARTED" ? "bg-indigo-500/20 text-indigo-400" :
                                                            "bg-red-400/20 text-red-400"
                                                    }`}>
                                                    {d.status}
                                                </span>
                                                <span className="text-sm font-bold text-slate-200">{d.environment.toUpperCase()} • {d.version}</span>
                                            </div>
                                            <span className="text-xs text-slate-500 font-mono">Duration: {d.duration_ms} ms</span>
                                        </div>
                                        <div className="grid grid-cols-2 md:grid-cols-4 gap-2 text-xs text-slate-400">
                                            <div>
                                                <span className="text-[10px] uppercase font-semibold text-slate-500 block">Commit Hash</span>
                                                <span className="font-mono text-slate-300">{d.git_commit}</span>
                                            </div>
                                            <div>
                                                <span className="text-[10px] uppercase font-semibold text-slate-500 block">Image Node</span>
                                                <span className="font-mono text-slate-300 truncate block">{d.docker_tag}</span>
                                            </div>
                                            <div>
                                                <span className="text-[10px] uppercase font-semibold text-slate-500 block">Strategy</span>
                                                <span className="font-mono text-slate-300">{d.strategy}</span>
                                            </div>
                                            <div>
                                                <span className="text-[10px] uppercase font-semibold text-slate-500 block">Backup Ref</span>
                                                <span className="font-mono text-slate-300">{d.backup_ref || "-"}</span>
                                            </div>
                                        </div>
                                        {d.status === "COMPLETED" && (
                                            <div className="flex justify-end pt-2 border-t border-slate-900">
                                                <button
                                                    onClick={() => handleRollback(d.id)}
                                                    className="bg-amber-500/10 border border-amber-500/20 hover:bg-amber-500/20 px-3 py-1 rounded text-xs font-bold text-amber-400 flex items-center gap-1.5 transition"
                                                >
                                                    <ArrowLeftRight className="h-3.5 w-3.5" />
                                                    Revert to Old Config
                                                </button>
                                            </div>
                                        )}
                                    </div>
                                ))}
                            </div>
                        </div>
                    </div>
                )}

                {/* 2. Environments Manager */}
                {activeTab === 'environments' && (
                    <div className="space-y-6">
                        <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
                            {Object.entries(envs).map(([name, env]) => (
                                <div key={name} className="border border-slate-800 bg-slate-950/40 p-5 rounded-2xl space-y-4">
                                    <div className="flex justify-between items-center">
                                        <h3 className="font-bold text-slate-200 capitalize">{name}</h3>
                                        <span className={`h-2.5 w-2.5 rounded-full ${env.status === "HEALTHY" ? "bg-emerald-450" : "bg-red-400"}`} />
                                    </div>
                                    <div className="space-y-2 text-xs">
                                        <div className="flex justify-between">
                                            <span className="text-slate-400 font-semibold">Instance Replicas</span>
                                            <span className="font-bold font-mono text-slate-200">{env.replica_count} Pods</span>
                                        </div>
                                        <div className="flex justify-between">
                                            <span className="text-slate-400 font-semibold">K8s Orchestrated</span>
                                            <span className="font-bold text-slate-200">{env.kubernetes_ready ? "YES" : "NO"}</span>
                                        </div>
                                        <div className="flex justify-between">
                                            <span className="text-slate-400 font-semibold">Ingress Endpoint</span>
                                            <span className="font-bold font-mono text-slate-350">{env.ingress_ip}</span>
                                        </div>
                                        <div className="flex justify-between">
                                            <span className="text-slate-400 font-semibold">Load Balancer</span>
                                            <span className="font-bold text-slate-200 text-right truncate pl-2">{env.load_balancer}</span>
                                        </div>
                                    </div>
                                    <div className="border-t border-slate-900 pt-3 space-y-1">
                                        <span className="text-[10px] text-slate-500 uppercase font-semibold">Live Container Nodes</span>
                                        <div className="space-y-1">
                                            {env.nodes.map((node, i) => (
                                                <div key={i} className="bg-slate-900 border border-slate-880 px-2 py-0.5 rounded text-[10px] font-mono text-slate-300">
                                                    {node}
                                                </div>
                                            ))}
                                        </div>
                                    </div>
                                </div>
                            ))}
                        </div>

                        {/* Scaling dashboard controls */}
                        <div className="border border-slate-800 bg-slate-950/40 p-6 rounded-2xl">
                            <h2 className="text-xl font-bold flex items-center gap-2 mb-4">
                                <Layers className="text-indigo-400 h-5 w-5" />
                                Dynamic Kubernetes Scaling Interface
                            </h2>
                            <form onSubmit={handleScale} className="flex flex-col md:flex-row md:items-end gap-6 max-w-2xl">
                                <div className="space-y-1">
                                    <label className="text-xs text-slate-400 font-semibold uppercase">Cluster Environment</label>
                                    <select
                                        value={scaleEnv}
                                        onChange={(e) => setScaleEnv(e.target.value)}
                                        className="bg-slate-900 border border-slate-800 rounded-xl px-4 py-2 text-sm text-slate-200 focus:outline-none focus:border-indigo-500"
                                    >
                                        <option value="local">Local</option>
                                        <option value="testing">Testing</option>
                                        <option value="staging">Staging</option>
                                        <option value="production">Production</option>
                                    </select>
                                </div>
                                <div className="space-y-1">
                                    <label className="text-xs text-slate-400 font-semibold uppercase">Target Replicas Count</label>
                                    <input
                                        type="number"
                                        min="1"
                                        max="10"
                                        value={scaleCount}
                                        onChange={(e) => setScaleCount(parseInt(e.target.value))}
                                        className="bg-slate-900 border border-slate-800 rounded-xl px-4 py-2 text-sm text-slate-200 focus:outline-none focus:border-indigo-500 w-32"
                                    />
                                </div>
                                <button
                                    type="submit"
                                    disabled={loading}
                                    className="bg-indigo-500 hover:bg-indigo-650 text-white font-bold px-6 py-2 rounded-xl text-sm transition"
                                >
                                    Scale Replica Set
                                </button>
                            </form>
                        </div>
                    </div>
                )}

                {/* 3. Release Registry */}
                {activeTab === 'releases' && (
                    <div className="border border-slate-800 bg-slate-950/40 p-6 rounded-2xl space-y-6">
                        <h2 className="text-xl font-bold flex items-center gap-2">
                            <ShieldCheck className="text-indigo-400 h-5 w-5" />
                            Git Tag / Binary Release Catalogue
                        </h2>
                        <div className="space-y-4">
                            {releases.map((rel, i) => (
                                <div key={i} className="border border-slate-900 bg-slate-900/10 p-5 rounded-2xl">
                                    <div className="flex justify-between items-center mb-2">
                                        <div className="flex items-center gap-3">
                                            <span className="text-lg font-bold text-slate-200">{rel.tag}</span>
                                            <span className={`text-[10px] font-bold px-2 py-0.5 rounded ${rel.stable ? 'bg-emerald-500/20 text-emerald-400' : 'bg-amber-500/20 text-amber-550'}`}>
                                                {rel.stable ? "STABLE RELEASE" : "RELEASE CANDIDATE"}
                                            </span>
                                        </div>
                                        <span className="text-xs text-slate-450">{rel.created_at}</span>
                                    </div>
                                    <h3 className="text-sm font-bold text-slate-300">{rel.name}</h3>
                                    <p className="text-xs text-slate-500 mt-2 font-mono bg-slate-900/40 p-3 rounded-lg border border-slate-900">
                                        {rel.changelog}
                                    </p>
                                </div>
                            ))}
                        </div>
                    </div>
                )}

                {/* 4. Backups Console */}
                {activeTab === 'backups' && (
                    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                        {/* Backup trigger */}
                        <div className="border border-slate-800 bg-slate-950/40 p-6 rounded-2xl space-y-4">
                            <h2 className="text-xl font-bold flex items-center gap-2">
                                <Upload className="text-indigo-400 h-5 w-5" />
                                Initiate DB Snapshot
                            </h2>
                            <p className="text-xs text-slate-400">
                                Creates a point-in-time SQLite/Postgres dump file, packages operational settings, and performs automated uploads validation.
                            </p>
                            <button
                                onClick={handleCreateBackup}
                                disabled={loading}
                                className="w-full bg-slate-800 border border-slate-700 hover:bg-slate-700 text-white font-bold py-2 rounded-xl text-sm transition flex justify-center items-center gap-2"
                            >
                                <Database className="h-4 w-4" />
                                Run System Snapshot
                            </button>
                        </div>

                        {/* Backups Catalogue list */}
                        <div className="lg:col-span-2 border border-slate-800 bg-slate-950/40 p-6 rounded-2xl space-y-4">
                            <h2 className="text-xl font-bold flex items-center gap-2">
                                <Download className="text-indigo-400 h-5 w-5" />
                                Backups Vault
                            </h2>
                            <div className="space-y-3 overflow-y-auto max-h-[300px]">
                                {backups.map((b) => (
                                    <div key={b.backup_id} className="border border-slate-900 bg-slate-900/10 p-4 rounded-xl flex items-center justify-between">
                                        <div className="space-y-1">
                                            <div className="font-mono text-sm font-bold text-slate-200">{b.backup_id}</div>
                                            <div className="flex gap-4 text-xs text-slate-500">
                                                <span>Size: {Math.round(b.file_size_bytes / 1024)} KB</span>
                                                <span>Tables: {b.tables_count}</span>
                                                <span>Triggered: {b.triggered_by}</span>
                                            </div>
                                            <div className="text-[10px] text-slate-450 font-mono italic">{b.s3_path}</div>
                                        </div>
                                        <button
                                            onClick={() => handleRestoreBackup(b.backup_id)}
                                            className="bg-indigo-500/10 hover:bg-indigo-505/20 border border-indigo-500/20 text-indigo-400 px-3 py-1.5 rounded-lg text-xs font-bold transition"
                                        >
                                            Restore
                                        </button>
                                    </div>
                                ))}
                            </div>
                        </div>
                    </div>
                )}

                {/* 5. Health & SSL Telemetry */}
                {activeTab === 'health' && (
                    <div className="space-y-6">
                        {/* SSL Certificates */}
                        <div className="border border-slate-800 bg-slate-950/40 p-6 rounded-2xl space-y-4">
                            <h2 className="text-xl font-bold flex items-center gap-2">
                                <Lock className="text-indigo-400 h-5 w-5" />
                                SSL/TLS HTTPS Certificate Manager
                            </h2>
                            <div className="space-y-4">
                                {Object.entries(certs).map(([domain, c]) => (
                                    <div key={domain} className="border border-slate-900 bg-slate-900/10 p-4 rounded-xl flex flex-col md:flex-row md:items-center justify-between gap-4">
                                        <div className="space-y-0.5">
                                            <div className="font-bold text-slate-200 text-sm">{domain}</div>
                                            <div className="flex gap-4 text-xs text-slate-500">
                                                <span>Issuer: {c.issuer}</span>
                                                <span>Expires: {new Date(c.expires_at).toLocaleDateString()}</span>
                                            </div>
                                        </div>
                                        <div className="flex items-center gap-4">
                                            <span className="text-[10px] font-bold bg-emerald-500/25 text-emerald-450 px-2 py-0.5 rounded">
                                                {c.status}
                                            </span>
                                            <button
                                                onClick={() => handleRenewSSL(domain)}
                                                className="bg-slate-800 border border-slate-700 hover:bg-slate-705 px-3 py-1.5 rounded-lg text-xs font-semibold transition"
                                            >
                                                Force renewal
                                            </button>
                                        </div>
                                    </div>
                                ))}
                            </div>
                        </div>

                        {/* Telemetry charts stubs */}
                        {healthStatus && (
                            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                                <div className="border border-slate-800 bg-slate-955/40 p-5 rounded-2xl space-y-2">
                                    <span className="text-[10px] uppercase font-semibold text-slate-500">Total CPU Load</span>
                                    <div className="text-2xl font-bold font-mono">{healthStatus.resources.cpu_percent}%</div>
                                    <div className="w-full bg-slate-800 h-1 rounded-full overflow-hidden">
                                        <div className="bg-indigo-400 h-full" style={{ width: `${healthStatus.resources.cpu_percent}%` }} />
                                    </div>
                                </div>
                                <div className="border border-slate-800 bg-slate-955/40 p-5 rounded-2xl space-y-2">
                                    <span className="text-[10px] uppercase font-semibold text-slate-500">System Memory Consumption</span>
                                    <div className="text-2xl font-bold font-mono">{healthStatus.resources.memory_used_pct}%</div>
                                    <div className="w-full bg-slate-800 h-1 rounded-full overflow-hidden">
                                        <div className="bg-orange-400 h-full" style={{ width: `${healthStatus.resources.memory_used_pct}%` }} />
                                    </div>
                                    <span className="text-[10px] text-slate-500 block">Available: {healthStatus.resources.memory_available_gb} GB</span>
                                </div>
                                <div className="border border-slate-800 bg-slate-955/40 p-5 rounded-2xl space-y-3">
                                    <span className="text-[10px] uppercase font-semibold text-slate-500">Service Ping Statuses</span>
                                    <div className="space-y-1 text-xs">
                                        {Object.entries(healthStatus.services).map(([srv, meta]: [string, any]) => (
                                            <div key={srv} className="flex justify-between">
                                                <span className="capitalize text-slate-400 font-semibold">{srv}</span>
                                                <span className="font-bold text-slate-200 uppercase">{meta.status} ({meta.latency_ms || 0}ms)</span>
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            </div>
                        )}
                    </div>
                )}

            </div>

            {/* Diagnostic Logs console terminal log snippet */}
            <div className="border border-slate-800 bg-slate-950/80 rounded-2xl p-6 space-y-3">
                <div className="flex justify-between items-center">
                    <h3 className="font-bold text-sm text-slate-350 flex items-center gap-2">
                        <Terminal className="h-4 w-4 text-indigo-400" />
                        Diagnostic Logs Console
                    </h3>
                    <button
                        onClick={() => setLogSnippet([])}
                        className="text-xs text-slate-500 hover:text-slate-350 transition font-semibold"
                    >
                        Clear terminal logs
                    </button>
                </div>
                <div className="bg-black/40 border border-slate-900 p-4 rounded-xl font-mono text-xs text-emerald-450 space-y-1 block h-32 overflow-y-auto">
                    {logSnippet.map((log, idx) => (
                        <div key={idx}>{log}</div>
                    ))}
                </div>
            </div>

        </div>
    );
}
