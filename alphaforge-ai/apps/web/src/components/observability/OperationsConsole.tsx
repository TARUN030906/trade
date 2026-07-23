'use client';

import React, { useState } from 'react';
import {
    Activity,
    Heart,
    BarChart3,
    AlertOctagon,
    Clock,
    Terminal,
    Database,
    Cpu,
    Layers,
    Search,
    Filter,
    CheckCircle,
    AlertTriangle,
    RefreshCw,
    Sliders,
    TrendingUp,
    FileText
} from 'lucide-react';

interface TraceSnapshot {
    id: string;
    correlation_id: string;
    trace_id: string;
    service_name: string;
    method: string;
    path: string;
    latency_ms: number;
    error_status: boolean;
    health: 'healthy' | 'degraded' | 'offline';
    alerts: string[];
    timestamp: string;
}

interface ServiceSlo {
    service_name: string;
    target: string;
    threshold: number;
    current: number;
    budget_remaining: number;
}

interface CapacityForecast {
    metric: string;
    current_val: number;
    threshold: number;
    growth_rate: number;
    days_to_breach: number;
    breach_date: string;
}

interface Incident {
    id: string;
    incident_type: string;
    severity: 'minor' | 'major' | 'critical';
    summary: string;
    status: 'open' | 'triaged' | 'resolved';
    elapsed_mins: number;
    timeline: { time: string; msg: string }[];
}

export default function OperationsConsole() {
    const [activeTab, setActiveTab] = useState<'overview' | 'traces' | 'slos' | 'capacity' | 'incidents'>('overview');

    // Traces State
    const [traces, setTraces] = useState<TraceSnapshot[]>([
        { id: '1', correlation_id: 'corr-8de', trace_id: 'tr-992a', service_name: 'Market Data Ingester', method: 'GET', path: '/market/quote/AAPL', latency_ms: 12.4, error_status: false, health: 'healthy', alerts: [], timestamp: new Date(Date.now() - 5000).toISOString() },
        { id: '2', correlation_id: 'corr-f45', trace_id: 'tr-5ce2', service_name: 'OMS Transaction Router', method: 'POST', path: '/order/execute', latency_ms: 512.8, error_status: true, health: 'degraded', alerts: ['high_latency_warning', 'http_error_alert'], timestamp: new Date(Date.now() - 45000).toISOString() },
        { id: '3', correlation_id: 'corr-b12', trace_id: 'tr-fe3a', service_name: 'Portfolio Analysis Hub', method: 'GET', path: '/portfolio/summary', latency_ms: 184.2, error_status: false, health: 'healthy', alerts: [], timestamp: new Date(Date.now() - 120000).toISOString() },
        { id: '4', correlation_id: 'corr-ac4', trace_id: 'tr-4410', service_name: 'AI regime models', method: 'POST', path: '/predict/regime', latency_ms: 310.5, error_status: false, health: 'healthy', alerts: [], timestamp: new Date(Date.now() - 300000).toISOString() }
    ]);

    // SLO Budget States
    const [slos, setSlos] = useState<ServiceSlo[]>([
        { service_name: 'Market Execution Service', target: 'Availability (%)', threshold: 99.9, current: 99.94, budget_remaining: 87.5 },
        { service_name: 'OMS Transaction Routing', target: 'Succeed Rate (%)', threshold: 99.5, current: 99.12, budget_remaining: 42.0 },
        { service_name: 'Portfolio Analysis Engine', target: 'Latency P95 (ms)', threshold: 200, current: 184.2, budget_remaining: 95.0 }
    ]);

    // Capacity Forecast
    const [forecasts, setForecasts] = useState<CapacityForecast[]>([
        { metric: 'Database Cluster Storage (GB)', current_val: 34.5, threshold: 80.0, growth_rate: 0.85, days_to_breach: 53, breach_date: '2026-09-13 (Estimate)' },
        { metric: 'K8s Cluster Node Memory (%)', current_val: 74.2, threshold: 90.0, growth_rate: 0.12, days_to_breach: 131, breach_date: '2026-11-30 (Estimate)' },
        { metric: 'Gateway Public API Log Partition (TB)', current_val: 1.22, threshold: 2.0, growth_rate: 0.05, days_to_breach: 15, breach_date: '2026-08-06 (CRITICAL Warning)' }
    ]);

    // Incidents list
    const [incidents, setIncidents] = useState<Incident[]>([
        {
            id: 'inc-01',
            incident_type: 'SLO_BREACH',
            severity: 'critical',
            summary: 'OMS Transaction success rate falls below 99.5% threshold bounds',
            status: 'open',
            elapsed_mins: 14,
            timeline: [
                { time: '15:45', msg: 'System check alert triggered automatically' },
                { time: '15:48', msg: 'On-call engineer paged via notification channels' },
                { time: '15:52', msg: 'Identified transient network timeout on core clearing API' }
            ]
        },
        {
            id: 'inc-02',
            incident_type: 'API_DEGRADATION',
            severity: 'minor',
            summary: 'AI Regime analysis model latency exceeds P95 thresholds (350ms)',
            status: 'resolved',
            elapsed_mins: 120,
            timeline: [
                { time: '13:00', msg: 'Anomalous model load detected' },
                { time: '14:30', msg: 'Scaling group launched additional models container node' },
                { time: '15:00', msg: 'Latency targets stabilized. Incident resolved.' }
            ]
        }
    ]);

    const handleResolveIncident = (id: string) => {
        setIncidents(incidents.map(inc => {
            if (inc.id === id) {
                return { ...inc, status: 'resolved' };
            }
            return inc;
        }));
    };

    return (
        <div className="min-h-screen text-slate-100 p-6 space-y-6" style={{ background: 'linear-gradient(135deg, #090e18 0%, #030509 100%)' }}>

            {/* Top Banner Control Panel Header */}
            <div className="flex flex-col md:flex-row md:items-center justify-between p-6 rounded-2xl border border-slate-800 bg-slate-900/40 backdrop-blur-md">
                <div>
                    <h1 className="text-3xl font-extrabold tracking-tight bg-gradient-to-r from-red-400 to-rose-350 bg-clip-text text-transparent">
                        Telemetry & Reliability Center
                    </h1>
                    <p className="text-slate-400 text-sm mt-1">
                        Centralized monitoring engine for OpenTelemetry request tracing, SLO budgets, capacity growth forecasts, and dependency health.
                    </p>
                </div>
                <div className="mt-4 md:mt-0 flex items-center space-x-3 bg-red-500/10 border border-red-500/20 px-4 py-2 rounded-xl">
                    <Activity className="text-red-400 h-5 w-5 animate-pulse" />
                    <div>
                        <div className="text-xs text-slate-400 uppercase font-semibold">Monitoring Gateway</div>
                        <div className="text-sm font-bold text-red-200">
                            Collector Active (99.98% SLA)
                        </div>
                    </div>
                </div>
            </div>

            {/* Tabs Switch */}
            <div className="flex flex-wrap gap-2 border-b border-slate-800 pb-px">
                <button
                    onClick={() => setActiveTab('overview')}
                    className={`px-4 py-2 text-sm font-bold border-b-2 transition ${activeTab === 'overview' ? 'border-red-400 text-red-400' : 'border-transparent text-slate-450 hover:text-slate-200'}`}
                >
                    Overview
                </button>
                <button
                    onClick={() => setActiveTab('traces')}
                    className={`px-4 py-2 text-sm font-bold border-b-2 transition ${activeTab === 'traces' ? 'border-red-400 text-red-400' : 'border-transparent text-slate-450 hover:text-slate-200'}`}
                >
                    Distributed Traces
                </button>
                <button
                    onClick={() => setActiveTab('slos')}
                    className={`px-4 py-2 text-sm font-bold border-b-2 transition ${activeTab === 'slos' ? 'border-red-400 text-red-400' : 'border-transparent text-slate-450 hover:text-slate-200'}`}
                >
                    SLOs & Budgets
                </button>
                <button
                    onClick={() => setActiveTab('capacity')}
                    className={`px-4 py-2 text-sm font-bold border-b-2 transition ${activeTab === 'capacity' ? 'border-red-400 text-red-400' : 'border-transparent text-slate-450 hover:text-slate-200'}`}
                >
                    Capacity Forecasts
                </button>
                <button
                    onClick={() => setActiveTab('incidents')}
                    className={`px-4 py-2 text-sm font-bold border-b-2 transition ${activeTab === 'incidents' ? 'border-red-400 text-red-400' : 'border-transparent text-slate-450 hover:text-slate-200'}`}
                >
                    Incidents Timeline ({incidents.filter(i => i.status === 'open').length})
                </button>
            </div>

            {/* Tabs Content */}
            <div className="space-y-6">

                {/* Tab 1. Overview */}
                {activeTab === 'overview' && (
                    <div className="space-y-6">

                        {/* System Health Indicators */}
                        <div className="grid grid-cols-1 md:grid-cols-4 gap-6">

                            <div className="border border-slate-800 bg-slate-950/45 p-5 rounded-2xl space-y-2">
                                <div className="flex justify-between items-center text-xs text-slate-400 uppercase font-semibold">
                                    <span>PostgreSQL Database</span>
                                    <Database className="text-emerald-450 h-4 w-4" />
                                </div>
                                <div className="text-2xl font-bold flex items-center gap-2">
                                    <span className="h-2.5 w-2.5 bg-emerald-500 rounded-full" />
                                    ONLINE
                                </div>
                                <div className="text-[11px] text-slate-500">Latency: 1.12 ms</div>
                            </div>

                            <div className="border border-slate-800 bg-slate-950/45 p-5 rounded-2xl space-y-2">
                                <div className="flex justify-between items-center text-xs text-slate-400 uppercase font-semibold">
                                    <span>Redis Telemetry Cache</span>
                                    <Layers className="text-emerald-450 h-4 w-4" />
                                </div>
                                <div className="text-2xl font-bold flex items-center gap-2">
                                    <span className="h-2.5 w-2.5 bg-emerald-500 rounded-full" />
                                    ONLINE
                                </div>
                                <div className="text-[11px] text-slate-500">Connected memory: 28.4 MB</div>
                            </div>

                            <div className="border border-slate-800 bg-slate-950/45 p-5 rounded-2xl space-y-2">
                                <div className="flex justify-between items-center text-xs text-slate-400 uppercase font-semibold">
                                    <span>Clearing Partner API</span>
                                    <Heart className="text-red-400 h-4 w-4" />
                                </div>
                                <div className="text-2xl font-bold flex items-center gap-2 text-red-400">
                                    <span className="h-2.5 w-2.5 bg-red-400 rounded-full animate-ping" />
                                    DEGRADED
                                </div>
                                <div className="text-[11px] text-slate-500">Latency spikes up to 450ms</div>
                            </div>

                            <div className="border border-slate-800 bg-slate-950/45 p-5 rounded-2xl space-y-2">
                                <div className="flex justify-between items-center text-xs text-slate-400 uppercase font-semibold">
                                    <span>Service Group CPU</span>
                                    <Cpu className="text-indigo-400 h-4 w-4" />
                                </div>
                                <div className="text-2xl font-bold">14.8 %</div>
                                <div className="text-[11px] text-slate-500">Threshold: max 90%</div>
                            </div>

                        </div>

                        {/* Layout Overview dashboard */}
                        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">

                            {/* Latency Telemetry Snapshot Logs */}
                            <div className="border border-slate-800 bg-slate-950/60 rounded-2xl p-6 space-y-4">
                                <h2 className="text-lg font-bold flex items-center gap-2">
                                    <Clock className="text-red-400" />
                                    Live Trace Telemetry Snapshots
                                </h2>
                                <div className="space-y-3">
                                    {traces.map(tr => (
                                        <div key={tr.id} className="flex items-center justify-between border-b border-slate-900 pb-3">
                                            <div>
                                                <div className="flex items-center gap-2">
                                                    <span className={`text-[10px] font-bold px-1.5 py-0.5 rounded font-mono ${tr.error_status ? 'bg-red-500/20 text-red-400' : 'bg-emerald-500/20 text-emerald-400'}`}>
                                                        {tr.method}
                                                    </span>
                                                    <span className="text-xs font-bold text-slate-200 font-mono">{tr.path}</span>
                                                </div>
                                                <div className="text-[10px] text-slate-500 mt-1 font-mono">
                                                    Trace: {tr.trace_id} • {tr.service_name}
                                                </div>
                                            </div>
                                            <div className="text-right">
                                                <span className={`text-sm font-bold font-mono ${tr.latency_ms > 200 ? 'text-amber-400' : 'text-slate-350'}`}>
                                                    {tr.latency_ms.toFixed(1)} ms
                                                </span>
                                            </div>
                                        </div>
                                    ))}
                                </div>
                            </div>

                            {/* Active Incident Summary timeline */}
                            <div className="border border-slate-800 bg-slate-950/60 rounded-2xl p-6 space-y-4">
                                <h2 className="text-lg font-bold flex items-center gap-2">
                                    <AlertOctagon className="text-red-400" />
                                    Operational Incidents Queue
                                </h2>
                                <div className="space-y-4">
                                    {incidents.filter(i => i.status === 'open').map(inc => (
                                        <div key={inc.id} className="border border-red-950/20 bg-red-950/5 p-4 rounded-xl space-y-2">
                                            <div className="flex justify-between items-center">
                                                <span className="text-[10px] font-extrabold uppercase bg-red-500 text-white px-2 py-0.5 rounded">
                                                    {inc.severity}
                                                </span>
                                                <span className="text-xs text-slate-500 font-semibold">{inc.elapsed_mins}m elapsed</span>
                                            </div>
                                            <div className="text-sm font-bold text-slate-200">{inc.summary}</div>

                                            <div className="border-t border-slate-900 mt-3 pt-3 space-y-1 text-xs text-slate-400">
                                                {inc.timeline.map((tick, idx) => (
                                                    <div key={idx} className="flex gap-2 font-mono">
                                                        <span className="text-red-400 font-bold">{tick.time}</span>
                                                        <span>{tick.msg}</span>
                                                    </div>
                                                ))}
                                            </div>
                                        </div>
                                    ))}
                                </div>
                            </div>

                        </div>

                    </div>
                )}

                {/* Tab 2. Distributed Tracing Explorer */}
                {activeTab === 'traces' && (
                    <div className="border border-slate-800 bg-slate-950/60 rounded-2xl p-6 space-y-6">
                        <div className="flex justify-between items-center">
                            <h2 className="text-xl font-bold flex items-center gap-2">
                                <Terminal className="text-red-400" />
                                Distributed Trace & Spans Explorer
                            </h2>
                            <button
                                onClick={() => setTraces([...traces])}
                                className="bg-slate-850 hover:bg-slate-800 border border-slate-700 px-3 py-1.5 rounded-lg text-xs font-semibold flex items-center gap-1.5 transition"
                            >
                                <RefreshCw className="h-3 w-3" /> Refresh Traces
                            </button>
                        </div>

                        <div className="overflow-x-auto">
                            <table className="w-full text-left text-xs border-collapse">
                                <thead>
                                    <tr className="border-b border-slate-800 text-slate-400">
                                        <th className="pb-3 font-semibold">Service Name</th>
                                        <th className="pb-3 font-semibold">HTTP Method</th>
                                        <th className="pb-3 font-semibold">Path Url</th>
                                        <th className="pb-3 font-semibold">Correlation ID</th>
                                        <th className="pb-3 font-semibold">Latency</th>
                                        <th className="pb-3 font-semibold">Alert Events</th>
                                    </tr>
                                </thead>
                                <tbody className="divide-y divide-slate-900">
                                    {traces.map(tr => (
                                        <tr key={tr.id} className="hover:bg-slate-900/20">
                                            <td className="py-3.5 font-semibold text-slate-300">{tr.service_name}</td>
                                            <td className="py-3.5">
                                                <span className={`px-1.5 py-0.5 rounded font-mono font-bold ${tr.error_status ? 'bg-red-500/20 text-red-400' : 'bg-emerald-500/20 text-emerald-400'}`}>
                                                    {tr.method}
                                                </span>
                                            </td>
                                            <td className="py-3.5 font-mono text-slate-350">{tr.path}</td>
                                            <td className="py-3.5 font-mono text-slate-450">{tr.correlation_id}</td>
                                            <td className="py-3.5 font-semibold font-mono text-slate-200">{tr.latency_ms} ms</td>
                                            <td className="py-3.5">
                                                {tr.alerts.map((al, idx) => (
                                                    <span key={idx} className="bg-red-500/10 text-red-400 border border-red-500/20 text-[9px] px-1.5 py-0.5 rounded ml-1 font-mono uppercase">
                                                        {al}
                                                    </span>
                                                )) || '-'}
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    </div>
                )}

                {/* Tab 3. SLO & SLA Budgets */}
                {activeTab === 'slos' && (
                    <div className="border border-slate-800 bg-slate-950/60 rounded-2xl p-6 space-y-6">
                        <h2 className="text-xl font-bold flex items-center gap-2">
                            <BarChart3 className="text-red-400" />
                            SLO Error Budget Burn Monitor
                        </h2>

                        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                            {slos.map((s, idx) => (
                                <div key={idx} className="border border-slate-900 bg-slate-900/30 p-5 rounded-2xl space-y-4">
                                    <div>
                                        <h3 className="font-bold text-slate-200">{s.service_name}</h3>
                                        <p className="text-[11px] text-slate-500 mt-0.5">Target: {s.target} &ge; {s.threshold}</p>
                                    </div>

                                    <div className="space-y-1">
                                        <div className="flex justify-between text-xs">
                                            <span className="text-slate-400 font-semibold">Running Value</span>
                                            <span className={`font-bold font-mono ${s.current < s.threshold ? 'text-red-400' : 'text-slate-200'}`}>
                                                {s.current}
                                            </span>
                                        </div>
                                        <div className="w-full bg-slate-800 h-2 rounded-full overflow-hidden">
                                            <div
                                                className={`h-full transition-all duration-500 ${s.current < s.threshold ? 'bg-red-500' : 'bg-emerald-400'}`}
                                                style={{ width: `${Math.min(100, (s.current / 100) * 100)}%` }}
                                            />
                                        </div>
                                    </div>

                                    <div className="space-y-1">
                                        <div className="flex justify-between text-xs">
                                            <span className="text-slate-400 font-semibold">Error Budget Remaining</span>
                                            <span className={`font-bold font-mono ${s.budget_remaining < 50 ? 'text-amber-400' : 'text-slate-200'}`}>
                                                {s.budget_remaining}%
                                            </span>
                                        </div>
                                        <div className="w-full bg-slate-800 h-2 rounded-full overflow-hidden">
                                            <div
                                                className="h-full bg-indigo-500 transition-all duration-500"
                                                style={{ width: `${s.budget_remaining}%` }}
                                            />
                                        </div>
                                    </div>

                                </div>
                            ))}
                        </div>
                    </div>
                )}

                {/* Tab 4. Capacity Forecasting Planners */}
                {activeTab === 'capacity' && (
                    <div className="border border-slate-800 bg-slate-950/60 rounded-2xl p-6 space-y-6">
                        <h2 className="text-xl font-bold flex items-center gap-2">
                            <TrendingUp className="text-red-400" />
                            Machine Learning Linear Regression Capacity Forecasts
                        </h2>

                        <div className="space-y-4">
                            {forecasts.map((f, idx) => (
                                <div key={idx} className="bg-slate-900/30 border border-slate-900 p-5 rounded-2xl flex flex-col md:flex-row md:items-center justify-between gap-6">
                                    <div className="space-y-1">
                                        <h3 className="font-bold text-slate-200 font-mono text-sm">{f.metric}</h3>
                                        <div className="flex items-center gap-4 text-xs text-slate-500 mt-1">
                                            <span>Usage Level: {f.current_val}</span>
                                            <span>Growth Slope: +{f.growth_rate}/day</span>
                                            <span>Threshold: {f.threshold}</span>
                                        </div>
                                    </div>

                                    <div className="text-right shrink-0">
                                        <div className="text-xs text-slate-400 uppercase font-semibold">Days to Limit Breach</div>
                                        <div className={`text-lg font-bold font-mono ${f.days_to_breach < 30 ? 'text-red-400 animate-pulse' : 'text-slate-200'}`}>
                                            {f.days_to_breach} days
                                        </div>
                                        <div className="text-[10px] text-slate-500 mt-0.5">{f.breach_date}</div>
                                    </div>
                                </div>
                            ))}
                        </div>
                    </div>
                )}

                {/* Tab 5. Incidents Timeline */}
                {activeTab === 'incidents' && (
                    <div className="border border-slate-800 bg-slate-950/60 rounded-2xl p-6 space-y-6">
                        <h2 className="text-xl font-bold flex items-center gap-2">
                            <AlertTriangle className="text-red-400" />
                            Operational Outage Incidents Timeline
                        </h2>

                        <div className="space-y-6">
                            {incidents.map((inc) => (
                                <div key={inc.id} className="border border-slate-900 bg-slate-900/10 p-5 rounded-2xl space-y-4">
                                    <div className="flex justify-between items-center">
                                        <div className="flex items-center gap-3">
                                            <span className={`text-[10px] font-extrabold uppercase px-2 py-0.5 rounded ${inc.severity === 'critical' ? 'bg-red-500 text-white animate-pulse' : 'bg-amber-500/20 text-amber-550'}`}>
                                                {inc.severity}
                                            </span>
                                            <span className="font-bold text-slate-200">{inc.incident_type}</span>
                                        </div>

                                        {inc.status === 'open' ? (
                                            <button
                                                onClick={() => handleResolveIncident(inc.id)}
                                                className="bg-slate-850 hover:bg-slate-800 border border-slate-705 px-3 py-1.5 rounded-lg text-xs font-semibold text-emerald-450 transition"
                                            >
                                                Acknowledge & Close
                                            </button>
                                        ) : (
                                            <span className="text-emerald-450 text-xs font-semibold flex items-center gap-1">
                                                <CheckCircle className="h-3.5 w-3.5" /> Resolved
                                            </span>
                                        )}
                                    </div>

                                    <h3 className="text-sm font-bold text-slate-300">{inc.summary}</h3>

                                    <div className="bg-slate-900/30 border border-slate-850 p-4 rounded-xl space-y-3">
                                        <div className="text-xs font-bold text-slate-400 uppercase">Audit Events Trail</div>
                                        <div className="space-y-2 text-xs">
                                            {inc.timeline.map((tick, idx) => (
                                                <div key={idx} className="flex gap-4 font-mono text-slate-450">
                                                    <span className="text-red-400 select-none">{tick.time}</span>
                                                    <span>{tick.msg}</span>
                                                </div>
                                            ))}
                                        </div>
                                    </div>
                                </div>
                            ))}
                        </div>
                    </div>
                )}

            </div>

        </div>
    );
}
