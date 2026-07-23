'use client';

import React, { useState } from 'react';
import {
    Globe,
    Database,
    CloudLightning,
    AlertOctagon,
    RefreshCw,
    Play,
    RotateCw,
    FolderLock,
    Flame,
    CheckCircle,
    FileCheck,
    AlertTriangle,
    History,
    Activity,
    Server
} from 'lucide-react';

interface RecoverySnapshot {
    recovery_id: string;
    region_id: string;
    environment: string;
    active_deployment: 'active' | 'standby' | 'failing_over' | 'offline';
    replication_health: 'synced' | 'lagging' | 'disconnected';
    backup_status: 'verified' | 'ongoing' | 'failed';
    latest_recovery_point: string;
    rto_sec: number;
    rpo_sec: number;
    failover_state: 'quiescent' | 'executing' | 'failedover' | 'failed';
    service_availability: number;
    data_integrity_score: number;
}

interface BackupRecord {
    id: string;
    backup_type: 'full' | 'incremental' | 'pitr';
    status: 'successful' | 'running' | 'failed';
    storage_path: string;
    checksum_sha256: string;
    size_bytes: number;
    verification: string;
    created_at: string;
}

interface ChaosExperiment {
    id: string;
    name: string;
    target: string;
    type: string;
    duration_sec: number;
    status: 'initiated' | 'completed' | 'failed';
    blast_radius_remediated: boolean;
}

export default function RecoveryCenter() {
    const [activeTab, setActiveTab] = useState<'status' | 'failover' | 'backups' | 'chaos'>('status');

    // Recovery State
    const [posture, setPosture] = useState<RecoverySnapshot>({
        recovery_id: 'rec-001',
        region_id: 'us-east-1 (Primary)',
        environment: 'production',
        active_deployment: 'active',
        replication_health: 'synced',
        backup_status: 'verified',
        latest_recovery_point: new Date(Date.now() - 15000).toISOString(),
        rto_sec: 30,
        rpo_sec: 10,
        failover_state: 'quiescent',
        service_availability: 99.99,
        data_integrity_score: 1.0
    });

    // Backups History
    const [backups, setBackups] = useState<BackupRecord[]>([
        { id: '1', backup_type: 'full', status: 'successful', storage_path: 's3://alphaforge-vault-backups/full/db_snap_weekly_2026-07-20.sql.gz', checksum_sha256: '9fde42ac5cd78201', size_bytes: 1073741824, verification: 'Signature Matches. Index verified.', created_at: new Date(Date.now() - 172800000).toISOString() },
        { id: '2', backup_type: 'incremental', status: 'successful', storage_path: 's3://alphaforge-vault-backups/incremental/db_inc_hourly_2026-07-22-1200.sql.gz', checksum_sha256: '8fceea2110c7104b', size_bytes: 42104000, verification: 'Passed. 0 gaps.', created_at: new Date(Date.now() - 14400000).toISOString() }
    ]);

    // Chaos Runs
    const [experiments, setExperiments] = useState<ChaosExperiment[]>([
        { id: 'ch-01', name: 'Secondary DB Replica crash', target: 'replica_db_instance_02', type: 'node_failure', duration_sec: 60, status: 'completed', blast_radius_remediated: true },
        { id: 'ch-02', name: 'Clearing API slow network latency', target: 'clearing_partner_bridge', type: 'latency_injection', duration_sec: 45, status: 'completed', blast_radius_remediated: true }
    ]);

    // Failover Drill steps log
    const [failoverLogs, setFailoverLogs] = useState<string[]>([]);
    const [failoverRunning, setFailoverRunning] = useState(false);

    const handleTriggerBackup = () => {
        const newBackup: BackupRecord = {
            id: String(backups.length + 1),
            backup_type: 'incremental',
            status: 'successful',
            storage_path: `s3://alphaforge-vault-backups/incremental/db_inc_ad_hoc_${uuid().hex.substring(0, 4)}.sql.gz`,
            checksum_sha256: 'sha256-' + Math.random().toString(16).substring(2, 10),
            size_bytes: 14500000,
            verification: 'Passed',
            created_at: new Date().toISOString()
        };
        setBackups([newBackup, ...backups]);
    };

    const uuid = () => {
        return { hex: uuidFake() };
    };

    const uuidFake = () => {
        return 'f0b8' + Math.random().toString(16).substring(2, 6);
    };

    const handleRunFailoverDrill = () => {
        setFailoverRunning(true);
        setFailoverLogs([
            '[LOG 16:20:01] Initiating manual multi-region failover sequence...',
            '[LOG 16:20:02] Draining global HTTP ingress traffic routing from primary us-east-1',
            '[LOG 16:20:04] Confirming stand-by cluster replication offsets (0 lost bytes verified)',
            '[LOG 16:20:06] Promoting standby database replica in secondary eu-west-1 to master write host',
            '[LOG 16:20:08] Configuring Global Route DNS records redirecting client entries to Secondary region',
            '[LOG 16:20:10] Multi-Region failover completed. standby has successfully assumed primary role.'
        ]);

        setPosture(prev => ({
            ...prev,
            region_id: 'eu-west-1 (Secondary)',
            active_deployment: 'active',
            failover_state: 'failedover'
        }));

        setTimeout(() => {
            setFailoverRunning(false);
        }, 4500);
    };

    const handleInjectChaos = (type: string, target: string) => {
        const newDrill: ChaosExperiment = {
            id: `ch-0${experiments.length + 1}`,
            name: `Simulating ${type.replace('_', ' ')}: ${target}`,
            target,
            type,
            duration_sec: 60,
            status: 'completed',
            blast_radius_remediated: true
        };
        setExperiments([newDrill, ...experiments]);
    };

    return (
        <div className="min-h-screen text-slate-100 p-6 space-y-6" style={{ background: 'linear-gradient(135deg, #090e18 0%, #030509 100%)' }}>

            {/* Top Banner Control Panel Header */}
            <div className="flex flex-col md:flex-row md:items-center justify-between p-6 rounded-2xl border border-slate-800 bg-slate-900/40 backdrop-blur-md">
                <div>
                    <h1 className="text-3xl font-extrabold tracking-tight bg-gradient-to-r from-red-400 to-rose-350 bg-clip-text text-transparent">
                        Disaster Recovery & Business Continuity Center
                    </h1>
                    <p className="text-slate-400 text-sm mt-1">
                        Enforce Active-Passive DNS failovers, coordinate logical database snapshots, and execute automated chaos partition drills.
                    </p>
                </div>
                <div className="mt-4 md:mt-0 flex items-center space-x-3 bg-red-500/10 border border-red-500/20 px-4 py-2 rounded-xl">
                    <Globe className="text-red-400 h-5 w-5 animate-pulse" />
                    <div>
                        <div className="text-xs text-slate-400 uppercase font-semibold">Active Region Deployment</div>
                        <div className="text-sm font-bold text-red-200">
                            {posture.region_id}
                        </div>
                    </div>
                </div>
            </div>

            {/* Tabs Selector */}
            <div className="flex flex-wrap gap-2 border-b border-slate-800 pb-px">
                <button
                    onClick={() => setActiveTab('status')}
                    className={`px-4 py-2 text-sm font-bold border-b-2 transition ${activeTab === 'status' ? 'border-red-400 text-red-400' : 'border-transparent text-slate-450 hover:text-slate-200'}`}
                >
                    Recovery Posture
                </button>
                <button
                    onClick={() => setActiveTab('failover')}
                    className={`px-4 py-2 text-sm font-bold border-b-2 transition ${activeTab === 'failover' ? 'border-red-400 text-red-400' : 'border-transparent text-slate-450 hover:text-slate-200'}`}
                >
                    Failover Console
                </button>
                <button
                    onClick={() => setActiveTab('backups')}
                    className={`px-4 py-2 text-sm font-bold border-b-2 transition ${activeTab === 'backups' ? 'border-red-400 text-red-400' : 'border-transparent text-slate-450 hover:text-slate-200'}`}
                >
                    Backup & Object Storage
                </button>
                <button
                    onClick={() => setActiveTab('chaos')}
                    className={`px-4 py-2 text-sm font-bold border-b-2 transition ${activeTab === 'chaos' ? 'border-red-400 text-red-400' : 'border-transparent text-slate-450 hover:text-slate-200'}`}
                >
                    Chaos Testing drills
                </button>
            </div>

            {/* Dashboard Content */}
            <div className="space-y-6">

                {/* Tab 1: Posture status Dashboard */}
                {activeTab === 'status' && (
                    <div className="space-y-6">

                        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">

                            <div className="border border-slate-800 bg-slate-950/45 p-5 rounded-2xl space-y-2">
                                <div className="flex justify-between items-center text-xs text-slate-400 uppercase font-semibold">
                                    <span>Replication Health</span>
                                    <Database className="text-emerald-450 h-4 w-4" />
                                </div>
                                <div className="text-2xl font-bold flex items-center gap-2">
                                    <span className="h-2.5 w-2.5 bg-emerald-500 rounded-full" />
                                    {posture.replication_health.toUpperCase()}
                                </div>
                                <div className="text-[11px] text-slate-500">WAL Lag: 0.8s (Objective &lt; 10s)</div>
                            </div>

                            <div className="border border-slate-800 bg-slate-950/45 p-5 rounded-2xl space-y-2">
                                <div className="flex justify-between items-center text-xs text-slate-400 uppercase font-semibold">
                                    <span>Backup Verifications</span>
                                    <FolderLock className="text-emerald-450 h-4 w-4" />
                                </div>
                                <div className="text-2xl font-bold flex items-center gap-2">
                                    <span className="h-2.5 w-2.5 bg-emerald-500 rounded-full" />
                                    {posture.backup_status.toUpperCase()}
                                </div>
                                <div className="text-[11px] text-slate-500">Latest PITR check: 12 minutes ago</div>
                            </div>

                            <div className="border border-slate-800 bg-slate-950/45 p-5 rounded-2xl space-y-2">
                                <div className="flex justify-between items-center text-xs text-slate-400 uppercase font-semibold">
                                    <span>Recovery Objective SLA (RTO)</span>
                                    <Server className="text-indigo-400 h-4 w-4" />
                                </div>
                                <div className="text-2xl font-bold">{posture.rto_sec} seconds</div>
                                <div className="text-[11px] text-slate-500">Current Promoted Duration: 8s</div>
                            </div>

                            <div className="border border-slate-800 bg-slate-950/45 p-5 rounded-2xl space-y-2">
                                <div className="flex justify-between items-center text-xs text-slate-400 uppercase font-semibold">
                                    <span>Data Integrity Score</span>
                                    <FileCheck className="text-emerald-450 h-4 w-4" />
                                </div>
                                <div className="text-2xl font-bold">{(posture.data_integrity_score * 100).toFixed(0)}%</div>
                                <div className="text-[11px] text-slate-500">0 checksum catalog differences detected</div>
                            </div>

                        </div>

                        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">

                            {/* Active-Passive Config maps */}
                            <div className="border border-slate-800 bg-slate-950/60 rounded-2xl p-6 space-y-4">
                                <h2 className="text-lg font-bold flex items-center gap-2">
                                    <Activity className="text-red-400" />
                                    Operational Active-Passive Infrastructure Regions
                                </h2>

                                <div className="space-y-4">

                                    <div className="border border-slate-900 bg-slate-900/30 p-4 rounded-xl flex justify-between items-center">
                                        <div>
                                            <div className="text-sm font-bold text-slate-200">US-EAST-1 (Northern Virginia)</div>
                                            <div className="text-xs text-slate-500 mt-1">Multi-AZ Database Cluster Writer</div>
                                        </div>
                                        <span className="text-[10px] font-bold bg-emerald-500/20 text-emerald-450 border border-emerald-500/30 px-2 py-0.5 rounded uppercase">
                                            Primary Active
                                        </span>
                                    </div>

                                    <div className="border border-slate-900 bg-slate-900/30 p-4 rounded-xl flex justify-between items-center border-dashed">
                                        <div>
                                            <div className="text-sm font-bold text-slate-400">EU-WEST-1 (Ireland Cluster)</div>
                                            <div className="text-xs text-slate-600 mt-1">Hot Standby Read Replica Engine Node</div>
                                        </div>
                                        <span className="text-[10px] font-bold bg-slate-800 text-slate-450 border border-slate-700 px-2 py-0.5 rounded uppercase">
                                            Standby Passive
                                        </span>
                                    </div>

                                </div>
                            </div>

                            {/* Verification Info alerts */}
                            <div className="border border-slate-800 bg-slate-950/60 rounded-2xl p-6 space-y-4">
                                <h2 className="text-lg font-bold flex items-center gap-2">
                                    <AlertTriangle className="text-red-400" />
                                    Split-Brain Prevention & Health Status
                                </h2>

                                <div className="bg-orange-500/10 border border-orange-500/20 p-4 rounded-xl flex gap-3 text-xs text-orange-400">
                                    <AlertOctagon className="h-5 w-5 shrink-0" />
                                    <div>
                                        <span className="font-bold">Automated Database Fencing</span>
                                        <p className="text-[11px] text-slate-405 mt-1 leading-relaxed">
                                            If health connections disconnect between primary and passive clusters, promotion triggers are delayed automatically until the global quorum lock verifies network health, completely mitigating split-brain databases.
                                        </p>
                                    </div>
                                </div>

                                <div className="bg-indigo-500/15 border border-indigo-500/20 p-4 rounded-xl flex gap-3 text-xs text-indigo-400">
                                    <CheckCircle className="h-5 w-5 shrink-0" />
                                    <div>
                                        <span className="font-bold">Continuous Logical Verification</span>
                                        <p className="text-[11px] text-slate-405 mt-1 leading-relaxed">
                                            Cron backup verify agents restore logical snapshots regularly inside temp test sandboxes, running checksum audits verifying database completeness.
                                        </p>
                                    </div>
                                </div>

                            </div>

                        </div>

                    </div>
                )}

                {/* Tab 2: Failover Console */}
                {activeTab === 'failover' && (
                    <div className="border border-slate-800 bg-slate-950/60 rounded-2xl p-6 space-y-6">
                        <div className="flex justify-between items-center">
                            <div>
                                <h2 className="text-xl font-bold flex items-center gap-2">
                                    <CloudLightning className="text-red-400" />
                                    Multi-Region Failover Controller
                                </h2>
                                <p className="text-xs text-slate-400 mt-1">
                                    Trigger manual active-passive promotion routing. This operation drains client traffic and promotes replicas.
                                </p>
                            </div>
                            <button
                                onClick={handleRunFailoverDrill}
                                disabled={failoverRunning}
                                className="bg-red-500 hover:bg-red-650 disabled:bg-red-950 px-4 py-2 rounded-xl text-xs font-bold font-semibold transition flex items-center gap-1.5"
                            >
                                <Play className="h-4 w-4" /> {failoverRunning ? 'Failing Over...' : 'Trigger Region Failover'}
                            </button>
                        </div>

                        {failoverLogs.length > 0 && (
                            <div className="bg-slate-900 border border-slate-850 p-5 rounded-2xl space-y-3">
                                <div className="text-xs font-bold text-slate-450 uppercase flex justify-between items-center">
                                    <span>Failover Execution Audit Logs</span>
                                    {failoverRunning && <RotateCw className="h-3.5 w-3.5 animate-spin text-red-400" />}
                                </div>
                                <div className="space-y-2 text-xs font-mono text-slate-300">
                                    {failoverLogs.map((log, idx) => (
                                        <div key={idx} className="flex gap-2">
                                            <span className="text-red-450 select-none">&gt;</span>
                                            <span>{log}</span>
                                        </div>
                                    ))}
                                </div>
                            </div>
                        )}
                    </div>
                )}

                {/* Tab 3: Backups & Restorations */}
                {activeTab === 'backups' && (
                    <div className="border border-slate-800 bg-slate-950/60 rounded-2xl p-6 space-y-6">
                        <div className="flex justify-between items-center">
                            <h2 className="text-xl font-bold flex items-center gap-2">
                                <FolderLock className="text-red-400" />
                                Snapshot Scheduling & Backup Registry
                            </h2>
                            <button
                                onClick={handleTriggerBackup}
                                className="bg-slate-850 hover:bg-slate-800 border border-slate-705 px-3 py-1.5 rounded-lg text-xs font-semibold flex items-center gap-1.5 transition"
                            >
                                <History className="h-4 w-4" /> Trigger Logical Backup
                            </button>
                        </div>

                        <div className="space-y-4">
                            {backups.map(b => (
                                <div key={b.id} className="bg-slate-900/30 border border-slate-900 p-4 rounded-xl flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                                    <div>
                                        <div className="flex items-center gap-2">
                                            <span className="text-xs font-extrabold uppercase font-mono bg-indigo-500/20 text-indigo-400 px-1.5 py-0.5 rounded">
                                                {b.backup_type}
                                            </span>
                                            <span className="text-sm font-bold text-slate-200 font-mono truncate max-w-md">{b.storage_path}</span>
                                        </div>

                                        <div className="flex items-center gap-4 text-[11px] text-slate-550 mt-1 font-mono">
                                            <span>SHA256: {b.checksum_sha256}</span>
                                            <span>Size: {(b.size_bytes / 1024 / 1024).toFixed(1)} MB</span>
                                            <span>Timestamp: {new Date(b.created_at).toLocaleTimeString()}</span>
                                        </div>
                                    </div>

                                    <span className="text-xs font-semibold text-emerald-450 flex items-center gap-1 shrink-0">
                                        <CheckCircle className="h-3.5 w-3.5 animate-pulse" /> {b.verification}
                                    </span>
                                </div>
                            ))}
                        </div>
                    </div>
                )}

                {/* Tab 4: Chaos Testing Center */}
                {activeTab === 'chaos' && (
                    <div className="border border-slate-800 bg-slate-950/60 rounded-2xl p-6 space-y-6">
                        <div>
                            <h2 className="text-xl font-bold flex items-center gap-2">
                                <Flame className="text-red-400 animate-pulse" />
                                Chaos Engineering Drill testbed
                            </h2>
                            <p className="text-xs text-slate-400 mt-1">
                                Inject anomalies targeting system configurations or databases replica nodes to evaluate platform auto-healing.
                            </p>
                        </div>

                        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">

                            <div className="border border-slate-900 bg-slate-900/30 p-5 rounded-2xl space-y-3">
                                <span className="text-xs font-bold text-slate-450 uppercase">Network Partition</span>
                                <h3 className="font-bold text-slate-200">Simulate Regional Outage</h3>
                                <p className="text-[11px] text-slate-650">Implements 100% routing packet blackholes between states.</p>
                                <button
                                    onClick={() => handleInjectChaos('network_partition', 'us-east-1_cross_region_link')}
                                    className="w-full bg-slate-850 hover:bg-slate-800 text-xs font-semibold border border-slate-700 py-2 rounded-lg text-red-400 mt-2 transition"
                                >
                                    Inject Partition Anomaly
                                </button>
                            </div>

                            <div className="border border-slate-900 bg-slate-900/30 p-5 rounded-2xl space-y-3">
                                <span className="text-xs font-bold text-slate-450 uppercase">Server Crash</span>
                                <h3 className="font-bold text-slate-200">Crash Database Standby</h3>
                                <p className="text-[11px] text-slate-650">Kills target container processes immediately simulating failover.</p>
                                <button
                                    onClick={() => handleInjectChaos('node_failure', 'postgres_replica_pod_03')}
                                    className="w-full bg-slate-850 hover:bg-slate-800 text-xs font-semibold border border-slate-700 py-2 rounded-lg text-red-400 mt-2 transition"
                                >
                                    Trigger Pod Crash
                                </button>
                            </div>

                            <div className="border border-slate-900 bg-slate-900/30 p-5 rounded-2xl space-y-3">
                                <span className="text-xs font-bold text-slate-450 uppercase">Latency Injection</span>
                                <h3 className="font-bold text-slate-200">Inject Redis Memory Gaps</h3>
                                <p className="text-[11px] text-slate-650">Funnels +200ms latency load to evaluate cache failures fallbacks.</p>
                                <button
                                    onClick={() => handleInjectChaos('latency_injection', 'redis_sentinel_cache_pool')}
                                    className="w-full bg-slate-850 hover:bg-slate-800 text-xs font-semibold border border-slate-700 py-2 rounded-lg text-red-400 mt-2 transition"
                                >
                                    Inject Cache Latency
                                </button>
                            </div>

                        </div>

                        {/* Historical Chaos drill outcomes */}
                        <div className="space-y-3 border-t border-slate-900 pt-6">
                            <h4 className="text-xs font-bold text-slate-450 uppercase">Recent Injection Runs</h4>
                            {experiments.map(exp => (
                                <div key={exp.id} className="bg-slate-900/10 border border-slate-900 px-4 py-3 rounded-lg flex items-center justify-between">
                                    <div className="flex items-center gap-3">
                                        <span className="text-xs font-bold text-slate-200">{exp.name}</span>
                                        <span className="text-[9px] font-mono border border-red-500/20 text-red-450 bg-red-500/5 px-2 py-0.5 rounded capitalize">
                                            {exp.type}
                                        </span>
                                    </div>
                                    <span className="text-xs font-semibold text-emerald-450 flex items-center gap-1 font-mono">
                                        <CheckCircle className="h-3.5 w-3.5" /> Blast Remediated (Auto-healed)
                                    </span>
                                </div>
                            ))}
                        </div>

                    </div>
                )}

            </div>

        </div>
    );
}
