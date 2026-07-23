'use client';

import React, { useState } from 'react';
import {
    Activity,
    AlertOctagon,
    CheckCircle2,
    Cpu,
    Database,
    ExternalLink,
    Flame,
    HardDrive,
    Heart,
    HelpCircle,
    Play,
    RotateCcw,
    Sliders,
    TrendingUp,
    Wind,
    Zap
} from 'lucide-react';

interface Incident {
    incident_id: string;
    service_id: string;
    severity: 'CRITICAL' | 'WARNING' | 'INFO';
    status: 'TRIGGERED' | 'DIAGNOSING' | 'REMEDIATING' | 'RESOLVED';
    summary: string;
    timestamp: string;
}

interface Remediation {
    snapshot_id: string;
    service_id: string;
    predicted_issue: string;
    approval_status: 'APPROVED' | 'BYPASSED' | 'PENDING' | 'REJECTED';
    executed_action: string;
    duration_ms: number;
}

export default function AIOpsDashboard() {
    const [activeTab, setActiveTab] = useState<'incidents' | 'rca' | 'healing' | 'capacity' | 'kb'>('incidents');

    // Custom states for premium feel dashboard
    const [incidents, setIncidents] = useState<Incident[]>([
        { incident_id: 'inc-92a', service_id: 'POSTGRESQL', severity: 'CRITICAL', status: 'RESOLVED', summary: 'Database connection pool utilization exceeded bounds (>95%)', timestamp: '2 mins ago' },
        { incident_id: 'inc-14b', service_id: 'THIRD_PARTY_GATEWAY', severity: 'WARNING', status: 'REMEDIATING', summary: 'API latency degradation on external providers gateway', timestamp: '10 mins ago' },
        { incident_id: 'inc-03c', service_id: 'CACHE_CLUSTER', severity: 'INFO', status: 'RESOLVED', summary: 'High Redis memory usage anomaly detected', timestamp: '1 hour ago' }
    ]);

    const [remediations, setRemediations] = useState<Remediation[]>([
        { snapshot_id: 'snap-f821', service_id: 'POSTGRESQL', predicted_issue: 'DATABASE_CONNECTION_EXHAUSTION', approval_status: 'BYPASSED', executed_action: 'RECLAIM_DB_CONNECTIONS', duration_ms: 180 },
        { snapshot_id: 'snap-c923', service_id: 'THIRD_PARTY_GATEWAY', predicted_issue: 'EXTERNAL_PROVIDER_API_TIMEOUT', approval_status: 'PENDING', executed_action: 'FAILOVER_TO_BACKUP_PROVIDER', duration_ms: 450 },
        { snapshot_id: 'snap-a012', service_id: 'CACHE_CLUSTER', predicted_issue: 'REDIS_MEMORY_LIMIT_EVICTION', approval_status: 'BYPASSED', executed_action: 'FLUSH_REDIS_CACHE', duration_ms: 95 }
    ]);

    const [metrics, setMetrics] = useState({
        cpu: 68.4,
        memory: 79.2,
        db_conns: 42,
        disk: 55.1
    });

    const [ingesting, setIngesting] = useState(false);
    const [rcaSearch, setRcaSearch] = useState('DATABASE_CONNECTION_EXHAUSTION');

    const triggerIngestion = () => {
        setIngesting(true);
        setTimeout(() => {
            // Ingest new critical incident
            const newInc: Incident = {
                incident_id: `inc-${Math.random().toString(36).substr(2, 3)}`,
                service_id: 'EVENT_BUS',
                severity: 'CRITICAL',
                status: 'TRIGGERED',
                summary: 'Message bus latency spike (Swelling queue backlogs)',
                timestamp: 'Just Now'
            };
            const newRem: Remediation = {
                snapshot_id: `snap-${Math.random().toString(36).substr(2, 4)}`,
                service_id: 'EVENT_BUS',
                predicted_issue: 'MESSAGE_BUS_BACKLOG_SWELL',
                approval_status: 'BYPASSED',
                executed_action: 'SCALE_CONSUMER_GROUP',
                duration_ms: 220
            };
            setIncidents(prev => [newInc, ...prev]);
            setRemediations(prev => [newRem, ...prev]);
            setMetrics(prev => ({ ...prev, cpu: 84.1, db_conns: 56 }));
            setIngesting(false);
        }, 1200);
    };

    const handleApproveRemediation = (snapId: string) => {
        setRemediations(prev => prev.map(r => r.snapshot_id === snapId ? { ...r, approval_status: 'APPROVED' } : r));
    };

    return (
        <div className="min-h-screen bg-slate-950 text-white p-6">
            {/* Top Banner Navigation */}
            <div className="flex justify-between items-center mb-8 border-b border-slate-900 pb-5">
                <div>
                    <h1 className="text-3xl font-extrabold text-transparent bg-clip-text bg-gradient-to-r from-red-400 via-pink-400 to-indigo-400">
                        AIOps Control Plane & Self-Healing
                    </h1>
                    <p className="text-slate-400 text-sm mt-1">
                        Predictive downtime mitigation, anomaly tracing, and closed-loop runbooks.
                    </p>
                </div>
                <div className="flex items-center gap-3">
                    <button
                        onClick={triggerIngestion}
                        disabled={ingesting}
                        className="flex items-center gap-2 bg-indigo-650 hover:bg-indigo-600 disabled:opacity-50 text-white px-4 py-2 rounded-lg text-sm font-semibold transition"
                    >
                        <Play size={14} className={ingesting ? 'animate-spin' : ''} />
                        {ingesting ? 'Ingesting telemetry...' : 'Simulate Telemetry Anomaly'}
                    </button>

                    <div className="flex items-center gap-2 bg-rose-500/10 border border-rose-500/20 text-rose-400 px-3 py-1.5 rounded-full text-xs font-semibold">
                        <span className="h-2.5 w-2.5 rounded-full bg-rose-500 animate-ping"></span>
                        AIOps Watcher Active
                    </div>
                </div>
            </div>

            {/* Tabs */}
            <div className="flex gap-4 mb-6 border-b border-slate-900 pb-2">
                <button
                    onClick={() => setActiveTab('incidents')}
                    className={`flex items-center gap-2 pb-2 text-sm font-semibold transition-all border-b-2 ${activeTab === 'incidents'
                            ? 'border-indigo-500 text-indigo-400'
                            : 'border-transparent text-slate-400 hover:text-slate-200'
                        }`}
                >
                    <AlertOctagon size={16} />
                    Incidents Intelligence ({incidents.length})
                </button>
                <button
                    onClick={() => setActiveTab('rca')}
                    className={`flex items-center gap-2 pb-2 text-sm font-semibold transition-all border-b-2 ${activeTab === 'rca'
                            ? 'border-indigo-500 text-indigo-400'
                            : 'border-transparent text-slate-400 hover:text-slate-200'
                        }`}
                >
                    <Activity size={16} />
                    Root Cause Explorer
                </button>
                <button
                    onClick={() => setActiveTab('healing')}
                    className={`flex items-center gap-2 pb-2 text-sm font-semibold transition-all border-b-2 ${activeTab === 'healing'
                            ? 'border-indigo-500 text-indigo-400'
                            : 'border-transparent text-slate-400 hover:text-slate-200'
                        }`}
                >
                    <Zap size={16} />
                    Self-Healing Console ({remediations.filter(r => r.approval_status === 'PENDING').length} Action Pending)
                </button>
                <button
                    onClick={() => setActiveTab('capacity')}
                    className={`flex items-center gap-2 pb-2 text-sm font-semibold transition-all border-b-2 ${activeTab === 'capacity'
                            ? 'border-indigo-500 text-indigo-400'
                            : 'border-transparent text-slate-400 hover:text-slate-200'
                        }`}
                >
                    <Sliders size={16} />
                    Resource Optimizations
                </button>
                <button
                    onClick={() => setActiveTab('kb')}
                    className={`flex items-center gap-2 pb-2 text-sm font-semibold transition-all border-b-2 ${activeTab === 'kb'
                            ? 'border-indigo-500 text-indigo-400'
                            : 'border-transparent text-slate-400 hover:text-slate-200'
                        }`}
                >
                    <CheckCircle2 size={16} />
                    Operational Knowledge Base
                </button>
            </div>

            {/* Tab Contents */}
            {activeTab === 'incidents' && (
                <div className="grid gap-6">
                    {/* Active status cards */}
                    <div className="grid grid-cols-4 gap-4">
                        <div className="bg-slate-900/40 border border-slate-900 rounded-xl p-4">
                            <span className="text-slate-500 text-xs block mb-1">Telemetry Status</span>
                            <span className="text-lg font-bold text-emerald-400 flex items-center gap-1.5">
                                <Heart size={16} className="text-emerald-500" />
                                HEALTHY
                            </span>
                        </div>
                        <div className="bg-slate-900/40 border border-slate-900 rounded-xl p-4">
                            <span className="text-slate-500 text-xs block mb-1">Active Incidents</span>
                            <span className="text-xl font-extrabold text-rose-500">
                                {incidents.filter(i => i.status !== 'RESOLVED').length}
                            </span>
                        </div>
                        <div className="bg-slate-900/40 border border-slate-900 rounded-xl p-4">
                            <span className="text-slate-500 text-xs block mb-1">Cpu load avg</span>
                            <span className="text-xl font-bold">{metrics.cpu}%</span>
                        </div>
                        <div className="bg-slate-900/40 border border-slate-900 rounded-xl p-4">
                            <span className="text-slate-500 text-xs block mb-1">DB Connection count</span>
                            <span className="text-xl font-bold text-indigo-400">{metrics.db_conns} / 100</span>
                        </div>
                    </div>

                    {/* Incident Log Table */}
                    <div className="bg-slate-900/30 border border-slate-900 rounded-xl p-5">
                        <h3 className="text-lg font-bold mb-4 flex items-center gap-2">
                            <AlertOctagon size={18} className="text-rose-550" />
                            Ingested Alerts & Incidents Log
                        </h3>
                        <div className="overflow-x-auto">
                            <table className="w-full text-sm text-left">
                                <thead className="bg-slate-950/70 text-slate-400 text-xs uppercase tracking-wider">
                                    <tr>
                                        <th className="p-3">ID</th>
                                        <th className="p-3">Service ID</th>
                                        <th className="p-3">Severity</th>
                                        <th className="p-3">Diagnostic State</th>
                                        <th className="p-3">Summary</th>
                                        <th className="p-3 text-right">Time</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {incidents.map(inc => (
                                        <tr key={inc.incident_id} className="border-b border-slate-900 hover:bg-slate-900/10">
                                            <td className="p-3 font-mono text-xs text-indigo-400">{inc.incident_id}</td>
                                            <td className="p-3 font-semibold">{inc.service_id}</td>
                                            <td className="p-3">
                                                <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${inc.severity === 'CRITICAL' ? 'bg-red-500/10 text-red-400 border border-red-500/20' :
                                                        inc.severity === 'WARNING' ? 'bg-amber-500/10 text-amber-400 border border-amber-500/20' :
                                                            'bg-blue-500/10 text-blue-400'
                                                    }`}>
                                                    {inc.severity}
                                                </span>
                                            </td>
                                            <td className="p-3">
                                                <span className="flex items-center gap-1.5 text-xs text-slate-300">
                                                    <span className={`h-1.5 w-1.5 rounded-full ${inc.status === 'RESOLVED' ? 'bg-emerald-500' : 'bg-rose-500 animate-pulse'
                                                        }`}></span>
                                                    {inc.status}
                                                </span>
                                            </td>
                                            <td className="p-3 text-slate-300">{inc.summary}</td>
                                            <td className="p-3 text-right text-slate-500 text-xs">{inc.timestamp}</td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    </div>
                </div>
            )}

            {activeTab === 'rca' && (
                <div className="grid md:grid-cols-3 gap-6">
                    <div className="bg-slate-900/50 border border-slate-900 rounded-xl p-5 h-fit text-sm">
                        <h3 className="font-bold border-b border-slate-800 pb-3 mb-4 flex items-center gap-2">
                            <Activity size={16} className="text-indigo-400" />
                            Incident Signatures
                        </h3>

                        <div className="grid gap-4">
                            <div>
                                <label className="text-slate-400 text-xs block mb-1">Select Triggered Issue</label>
                                <select
                                    value={rcaSearch}
                                    onChange={e => setRcaSearch(e.target.value)}
                                    className="w-full bg-slate-950 border border-slate-800 rounded px-3 py-2 text-white outline-none focus:border-indigo-500"
                                >
                                    <option value="DATABASE_CONNECTION_EXHAUSTION">Database Connection Exhaustion</option>
                                    <option value="EXTERNAL_PROVIDER_API_TIMEOUT">External Provider API Timeout</option>
                                    <option value="MESSAGE_BUS_BACKLOG_SWELL">Message Bus Backlog Swell</option>
                                    <option value="REDIS_MEMORY_LIMIT_EVICTION">Redis Memory eviction</option>
                                </select>
                            </div>

                            <div className="bg-slate-950/80 border border-slate-900 p-4 rounded text-xs leading-normal">
                                <strong>Anomalous Metric Trigger:</strong> error_rate &gt; 5%, latency_ms exceeded SLA limits. RCA module automatically analyzes dependencies to construct diagnostic paths.
                            </div>
                        </div>
                    </div>

                    <div className="md:col-span-2 bg-slate-900/50 border border-slate-900 rounded-xl p-5">
                        <h3 className="font-bold border-b border-slate-800 pb-3 mb-4 flex items-center gap-2">
                            <Activity size={16} className="text-indigo-400" />
                            Dependency Outage graph
                        </h3>

                        {/* Simulated RCA Graph layout */}
                        <div className="grid md:grid-cols-3 gap-4 pt-4">
                            <div className="bg-slate-950 border border-slate-850 p-4 rounded-lg text-center relative border-rose-500/30">
                                <span className="text-[10px] text-rose-500 bg-rose-500/10 px-1 border border-rose-500/20 rounded absolute top-2 right-2">OUTAGE ROOT</span>
                                <Database size={24} className="mx-auto mb-2 text-rose-500" />
                                <h4 className="font-mono text-xs font-bold">{rcaSearch.split('_')[0]}</h4>
                                <p className="text-[10px] text-slate-500 mt-1">Saturated DB Pools</p>
                                <div className="text-xs font-semibold text-rose-400 mt-2">Confidence: 92%</div>
                            </div>

                            <div className="bg-slate-950 border border-slate-850 p-4 rounded-lg text-center relative border-amber-500/30 flex flex-col justify-center">
                                <div className="text-slate-500 font-bold mb-1">➔</div>
                                <Flame size={24} className="mx-auto mb-2 text-amber-500" />
                                <h4 className="font-mono text-xs font-bold">API GATEWAY</h4>
                                <p className="text-[10px] text-slate-500 mt-1">Pending connection queues</p>
                                <div className="text-xs font-semibold text-amber-400 mt-2">504 Gateway Overloads</div>
                            </div>

                            <div className="bg-slate-950 border border-slate-850 p-4 rounded-lg text-center relative border-slate-800 flex flex-col justify-center">
                                <div className="text-slate-550 font-bold mb-1">➔</div>
                                <Wind size={24} className="mx-auto mb-2 text-slate-400" />
                                <h4 className="font-mono text-xs font-bold">FRONTED SHELL</h4>
                                <p className="text-[10px] text-slate-500 mt-1">Http 502 visible errors</p>
                                <div className="text-xs font-semibold text-slate-400 mt-2">Client Retries SWARM</div>
                            </div>
                        </div>

                        <div className="mt-6 bg-slate-950 p-4 rounded border border-slate-850 text-xs">
                            <strong className="text-indigo-400 uppercase tracking-widest block mb-2">Detailed RCA Summary:</strong>
                            The AIOps analyzer confirmed database connection exhaustion. High parallel API traffic spiked connections to 98% limits. Dynamic Remediation suggest: trigger automatic connection recovery and scaling up DB max connections config limit pool attributes.
                        </div>
                    </div>
                </div>
            )}

            {activeTab === 'healing' && (
                <div className="grid gap-6">
                    <div className="bg-slate-900/30 border border-slate-900 rounded-xl p-5">
                        <h3 className="text-lg font-bold mb-4 flex items-center gap-2">
                            <Zap size={18} className="text-amber-500" />
                            Automated Remedies snapshot audits
                        </h3>

                        <div className="grid gap-4">
                            {remediations.map(rem => (
                                <div key={rem.snapshot_id} className="bg-slate-900/50 border border-slate-850 rounded-xl p-5 flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
                                    <div>
                                        <div className="flex items-center gap-2">
                                            <span className="text-[10px] font-mono bg-indigo-500/10 text-indigo-400 px-2 py-0.5 border border-indigo-500/20 rounded">
                                                {rem.snapshot_id}
                                            </span>
                                            <h4 className="font-bold text-sm text-slate-200">{rem.predicted_issue}</h4>
                                        </div>
                                        <p className="text-xs text-slate-400 mt-2">
                                            Target Service: <span className="font-semibold text-slate-350">{rem.service_id}</span> | Action: <span className="font-mono text-indigo-305 font-bold text-xs">{rem.executed_action}</span>
                                        </p>
                                    </div>

                                    <div className="flex items-center gap-3">
                                        <span className="text-xs text-slate-500">Duration: {rem.duration_ms}ms</span>

                                        {rem.approval_status === 'PENDING' ? (
                                            <div className="flex gap-2">
                                                <button
                                                    onClick={() => handleApproveRemediation(rem.snapshot_id)}
                                                    className="bg-amber-600 hover:bg-amber-500 text-white font-semibold text-xs px-3 py-1.5 rounded transition"
                                                >
                                                    Approve Action
                                                </button>
                                            </div>
                                        ) : (
                                            <span className={`px-2 py-1 border rounded text-xs font-bold ${rem.approval_status === 'APPROVED' || rem.approval_status === 'BYPASSED'
                                                    ? 'bg-emerald-500/10 border-emerald-500/20 text-emerald-400'
                                                    : 'bg-rose-500/10 border-rose-500/20 text-rose-400'
                                                }`}>
                                                {rem.approval_status}
                                            </span>
                                        )}
                                    </div>
                                </div>
                            ))}
                        </div>
                    </div>
                </div>
            )}

            {activeTab === 'capacity' && (
                <div className="grid md:grid-cols-3 gap-6">
                    <div className="bg-slate-900/50 border border-slate-900 rounded-xl p-5">
                        <h3 className="font-bold border-b border-slate-800 pb-3 mb-4 flex items-center gap-2">
                            <Cpu size={16} className="text-indigo-400" />
                            Sizing Metrics
                        </h3>

                        <div className="grid gap-4 text-sm">
                            <div className="bg-slate-950 p-3.5 rounded border border-slate-900 flex justify-between items-center">
                                <span>CPU Sizing allocation</span>
                                <span className="font-bold text-indigo-400">{metrics.cpu}%</span>
                            </div>
                            <div className="bg-slate-950 p-3.5 rounded border border-slate-900 flex justify-between items-center">
                                <span>Memory Allocation Limit</span>
                                <span className="font-bold text-indigo-400">{metrics.memory}%</span>
                            </div>
                            <div className="bg-slate-950 p-3.5 rounded border border-slate-900 flex justify-between items-center">
                                <span>Disk space consumed</span>
                                <span className="font-bold text-indigo-400">{metrics.disk}%</span>
                            </div>
                        </div>
                    </div>

                    <div className="md:col-span-2 bg-slate-900/50 border border-slate-900 rounded-xl p-5">
                        <h3 className="font-bold border-b border-slate-800 pb-3 mb-4 flex items-center gap-2">
                            <TrendingUp size={16} className="text-indigo-400" />
                            Optimization Plan Suggestions
                        </h3>

                        <div className="grid gap-3">
                            <div className="border border-slate-850 hover:border-slate-800 p-4 rounded-lg bg-slate-950/20 text-xs">
                                <div className="flex justify-between items-center mb-2">
                                    <span className="font-bold text-amber-400 uppercase tracking-widest text-[9px] bg-amber-500/10 border border-amber-500/20 px-2 py-0.5 rounded">WARNING</span>
                                    <span className="text-slate-500">Resource: MEMORY</span>
                                </div>
                                <p className="text-slate-300">Memory usage at {metrics.memory}% is near the 85% warning threshold. Recommending shifting resource requests dynamically to avoid OOM exceptions.</p>
                            </div>

                            <div className="border border-slate-850 hover:border-slate-800 p-4 rounded-lg bg-slate-950/20 text-xs">
                                <div className="flex justify-between items-center mb-2">
                                    <span className="font-bold text-emerald-400 uppercase tracking-widest text-[9px] bg-emerald-500/10 border border-emerald-500/20 px-2 py-0.5 rounded">EFFICIENT</span>
                                    <span className="text-slate-500">Resource: CPU</span>
                                </div>
                                <p className="text-slate-300">Average CPU utilization is stable. No node scaling triggers active at current load factors.</p>
                            </div>
                        </div>
                    </div>
                </div>
            )}

            {activeTab === 'kb' && (
                <div className="grid gap-6">
                    <div className="bg-slate-900/30 border border-slate-900 rounded-xl p-5">
                        <h3 className="text-lg font-bold mb-4 flex items-center gap-2">
                            <CheckCircle2 size={18} className="text-indigo-400" />
                            Incidents learning runbooks
                        </h3>

                        <div className="grid gap-4">
                            <div className="bg-slate-950 border border-slate-900 rounded-xl p-5">
                                <h4 className="font-bold text-sm text-indigo-400">Runbook RB-0821: Database connection recovery</h4>
                                <p className="text-slate-400 text-xs mt-2 leading-relaxed">
                                    Triggered during database connection exhaustion events. Steps: 1. Clean idle connection pools. 2. Verify backend connection bounds counters. 3. Automatically restart connections pools listener if threshold limits are breached.
                                </p>
                                <div className="mt-4 flex gap-2 justify-end">
                                    <span className="bg-emerald-500/15 border border-emerald-500/25 text-emerald-400 text-[10px] font-semibold px-2.5 py-1 rounded">Execution success rate: 98%</span>
                                </div>
                            </div>

                            <div className="bg-slate-950 border border-slate-900 rounded-xl p-5">
                                <h4 className="font-bold text-sm text-indigo-400">Runbook RB-C450: API Gateway provider bypass</h4>
                                <p className="text-slate-400 text-xs mt-2 leading-relaxed">
                                    Triggered under third-party gateway api latency warnings. Steps: 1. Assert circuit breaker threshold checks. 2. Automatically redirect traffic paths to backup endpoint zones.
                                </p>
                                <div className="mt-4 flex gap-2 justify-end">
                                    <span className="bg-emerald-500/15 border border-emerald-500/25 text-emerald-400 text-[10px] font-semibold px-2.5 py-1 rounded">Execution success rate: 85%</span>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}
