'use client';

import React, { useState, useEffect } from 'react';
import {
    Shield,
    AlertTriangle,
    Key,
    Activity,
    Terminal,
    RotateCw,
    AlertOctagon,
    CheckCircle,
    Clock,
    Globe,
    UserX,
    Lock,
    Smartphone,
    Eye,
    EyeOff,
    RefreshCw,
    Sliders,
    DollarSign
} from 'lucide-react';

interface Policy {
    id: string;
    name: string;
    mfa_required: boolean;
    session_timeout_minutes: number;
    max_concurrent_sessions: number;
    is_active: boolean;
}

interface Incident {
    id: string;
    severity: 'low' | 'medium' | 'high' | 'critical';
    incident_type: string;
    description: string;
    src_ip: string;
    status: string;
    timestamp: string;
}

interface UserSession {
    id: string;
    device: string;
    ip: string;
    location: string;
    last_active: string;
}

interface VaultSecret {
    id: string;
    key: string;
    version: number;
    last_rotated: string;
    type: string;
}

export default function SecurityConsole() {
    // Posture States
    const [riskScore, setRiskScore] = useState(88);
    const [mfaPct, setMfaPct] = useState(72);

    // Policies States
    const [policies, setPolicies] = useState<Policy[]>([
        { id: '1', name: 'AlphaForge Corporate policy', mfa_required: true, session_timeout_minutes: 60, max_concurrent_sessions: 3, is_active: true },
        { id: '2', name: 'Developer Sandbox Config', mfa_required: false, session_timeout_minutes: 180, max_concurrent_sessions: 5, is_active: true }
    ]);

    // Incidents States
    const [incidents, setIncidents] = useState<Incident[]>([
        { id: '1', severity: 'high', incident_type: 'brute_force', description: 'Failed login limit range exceeded for dev01 from IP 198.51.100.42', src_ip: '198.51.100.42', status: 'open', timestamp: new Date(Date.now() - 3600000).toISOString() },
        { id: '2', severity: 'critical', incident_type: 'privilege_escalation', description: 'Unauthorized access upgrade attempt triggered by machine service token on portfolio DB writer', src_ip: '192.168.1.104', status: 'open', timestamp: new Date(Date.now() - 7200000).toISOString() },
        { id: '3', severity: 'low', incident_type: 'anomalous_login', description: 'User login from unfamiliar geolocation: Helsinki, FI', src_ip: '74.120.14.88', status: 'resolved', timestamp: new Date(Date.now() - 86400000).toISOString() }
    ]);

    // Sessions list
    const [sessions, setSessions] = useState<UserSession[]>([
        { id: 'sess_01', device: 'macOS Chrome 124.0', ip: '127.0.0.1', location: 'Staging Desktop', last_active: 'Active Now' },
        { id: 'sess_02', device: 'iOS Safari 17.4', ip: '198.51.100.12', location: 'Mobile Client (New York, US)', last_active: '5 minutes ago' },
        { id: 'sess_03', device: 'Ubuntu Node API Agent', ip: '172.16.54.91', location: 'Internal Subnet server', last_active: '2 hours ago' }
    ]);

    // Secrets list
    const [secrets, setSecrets] = useState<VaultSecret[]>([
        { id: '1', key: 'production.db.password', version: 3, last_rotated: '2026-07-02T12:00:00Z', type: 'Database Credential' },
        { id: '2', key: 'payment.stripe.webhook_key', version: 1, last_rotated: '2026-06-15T12:00:00Z', type: 'Webhook Secret' },
        { id: '3', key: 'auth.jwt.signing_key', version: 5, last_rotated: '2026-07-22T08:00:00Z', type: 'Signing Key' }
    ]);

    // Toggle Policy property helper
    const handleTogglePolicyMfa = (id: string) => {
        setPolicies(policies.map(p => {
            if (p.id === id) {
                const nextMfa = !p.mfa_required;
                if (p.id === '1') {
                    // Adjust MFA coverage % based on corporate policies
                    setMfaPct(nextMfa ? 100 : 35);
                }
                return { ...p, mfa_required: nextMfa };
            }
            return p;
        }));
    };

    const handleRevokeSession = (id: string) => {
        setSessions(sessions.filter(s => s.id !== id));
    };

    const handleRotateSecret = (id: string) => {
        setSecrets(secrets.map(s => {
            if (s.id === id) {
                return {
                    ...s,
                    version: s.version + 1,
                    last_rotated: new Date().toISOString()
                };
            }
            return s;
        }));
    };

    const handleTriageIncident = (id: string, newStatus: string) => {
        setIncidents(incidents.map(inc => {
            if (inc.id === id) {
                return { ...inc, status: newStatus };
            }
            return inc;
        }));
        // If a high/critical incident is resolved, boost risk score
        setRiskScore(prev => Math.min(100, prev + 5));
    };

    return (
        <div className="min-h-screen text-slate-100 p-6 space-y-6" style={{ background: 'linear-gradient(135deg, #090e18 0%, #030509 100%)' }}>

            {/* Top Banner Dashboard */}
            <div className="flex flex-col md:flex-row md:items-center justify-between p-6 rounded-2xl border border-slate-800 bg-slate-900/40 backdrop-blur-md">
                <div>
                    <h1 className="text-3xl font-extrabold tracking-tight bg-gradient-to-r from-red-400 to-rose-350 bg-clip-text text-transparent">
                        Operational Security & Identity plane
                    </h1>
                    <p className="text-slate-400 text-sm mt-1">
                        Centrally enforce SOC 2 metrics, rotate vault secrets, revoke rogue sub-device sessions, and triage firewall intrusion alarms.
                    </p>
                </div>
                <div className="mt-4 md:mt-0 flex items-center space-x-3 bg-red-500/10 border border-red-500/20 px-4 py-2 rounded-xl">
                    <Shield className="text-red-400 h-5 w-5 animate-pulse" />
                    <div>
                        <div className="text-xs text-slate-400 uppercase font-semibold">Posture Status</div>
                        <div className="text-sm font-bold text-red-200">
                            Vault integration online
                        </div>
                    </div>
                </div>
            </div>

            {/* Posture Metrics Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">

                {/* Risk Score */}
                <div className="border border-slate-800 bg-slate-950/40 rounded-2xl p-5 space-y-2 flex flex-col justify-between">
                    <div className="flex justify-between items-center">
                        <span className="text-xs text-slate-400 font-semibold uppercase">Security Risk Score</span>
                        <Lock className="text-red-400 h-4 w-4" />
                    </div>
                    <div className="flex items-baseline gap-2">
                        <span className="text-4xl font-extrabold text-slate-100">{riskScore}</span>
                        <span className="text-xs text-emerald-400 font-medium font-mono">/100 (Optimal)</span>
                    </div>
                    <div className="w-full bg-slate-800 h-1.5 rounded-full overflow-hidden">
                        <div
                            className="h-full bg-gradient-to-r from-red-400 to-emerald-400 transition-all duration-500"
                            style={{ width: `${riskScore}%` }}
                        />
                    </div>
                </div>

                {/* MFA Coverage */}
                <div className="border border-slate-800 bg-slate-950/40 rounded-2xl p-5 space-y-2 flex flex-col justify-between">
                    <div className="flex justify-between items-center">
                        <span className="text-xs text-slate-400 font-semibold uppercase">Identity MFA Coverage</span>
                        <Smartphone className="text-indigo-400 h-4 w-4" />
                    </div>
                    <div className="flex items-baseline gap-2">
                        <span className="text-4xl font-extrabold text-slate-100">{mfaPct}%</span>
                        <span className="text-xs text-slate-400">of active accounts</span>
                    </div>
                    <div className="w-full bg-slate-800 h-1.5 rounded-full overflow-hidden">
                        <div
                            className="h-full bg-indigo-500 transition-all duration-500"
                            style={{ width: `${mfaPct}%` }}
                        />
                    </div>
                </div>

                {/* Active sessions */}
                <div className="border border-slate-800 bg-slate-950/40 rounded-2xl p-5 space-y-2">
                    <div className="flex justify-between items-center text-xs text-slate-400 font-semibold uppercase">
                        <span>Sessions Monitored</span>
                        <Activity className="text-emerald-450 h-4 w-4 shrink-0" />
                    </div>
                    <div className="text-4xl font-extrabold text-slate-100">{sessions.length}</div>
                    <div className="text-[11px] text-slate-400">Total active tokens in Redis security cache</div>
                </div>

                {/* Incident Summary */}
                <div className="border border-slate-800 bg-slate-950/40 rounded-2xl p-5 space-y-2">
                    <div className="flex justify-between items-center text-xs text-slate-400 font-semibold uppercase">
                        <span>Open Threats</span>
                        <AlertTriangle className="text-amber-400 h-5 w-5 shrink-0" />
                    </div>
                    <div className="text-4xl font-extrabold text-slate-100">
                        {incidents.filter(i => i.status === 'open').length}
                    </div>
                    <div className="text-[11px] text-slate-400">Pending firewall triggers requiring response</div>
                </div>

            </div>

            {/* Grid: Policies & Incidents */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">

                {/* Dynamic Policies Panel */}
                <div className="border border-slate-800 bg-slate-950/60 rounded-2xl p-6 space-y-6">
                    <h2 className="text-xl font-bold flex items-center gap-2">
                        <Sliders className="text-red-400" />
                        Adaptive Security Policy Engine
                    </h2>

                    <div className="space-y-4">
                        {policies.map(p => (
                            <div key={p.id} className="border border-slate-900 bg-slate-900/30 p-4 rounded-xl space-y-3">
                                <div className="flex justify-between items-center">
                                    <span className="font-bold text-slate-200">{p.name}</span>
                                    <span className={`text-[10px] uppercase font-bold border px-1.5 py-0.5 rounded ${p.is_active ? 'border-emerald-500/20 text-emerald-400' : 'border-slate-700 text-slate-400'}`}>
                                        {p.is_active ? 'Active' : 'Inactive'}
                                    </span>
                                </div>

                                <div className="grid grid-cols-1 sm:grid-cols-3 gap-2 text-xs pt-1">
                                    <div className="bg-slate-900 px-3 py-2 rounded-lg border border-slate-850 flex justify-between items-center">
                                        <span className="text-slate-400">Idle Timeout</span>
                                        <span className="font-bold">{p.session_timeout_minutes}m</span>
                                    </div>
                                    <div className="bg-slate-900 px-3 py-2 rounded-lg border border-slate-850 flex justify-between items-center">
                                        <span className="text-slate-400">Max Sessions</span>
                                        <span className="font-bold">{p.max_concurrent_sessions}</span>
                                    </div>
                                    <button
                                        onClick={() => handleTogglePolicyMfa(p.id)}
                                        className={`px-3 py-2 rounded-lg border font-semibold transition text-left flex justify-between items-center ${p.mfa_required ? 'bg-indigo-500/10 border-indigo-500/30 text-indigo-400' : 'bg-slate-900 border-slate-850 text-slate-400'}`}
                                    >
                                        <span>MFA Enforcement</span>
                                        <span className="font-bold">{p.mfa_required ? 'ON' : 'OFF'}</span>
                                    </button>
                                </div>
                            </div>
                        ))}
                    </div>

                    <div className="p-4 rounded-xl bg-orange-500/10 border border-orange-500/20 flex gap-3 text-xs text-orange-400">
                        <Lock className="h-5 w-5 shrink-0" />
                        <div>
                            <span className="font-bold">SOC 2 Compliance Policy Switch</span>
                            <p className="text-[11px] text-slate-400 mt-1">
                                Deactivating MFA on production policies triggers immediate log alerting events directly routed to external auditors.
                            </p>
                        </div>
                    </div>
                </div>

                {/* Threat Center Incidents */}
                <div className="border border-slate-800 bg-slate-950/60 rounded-2xl p-6 space-y-6">
                    <h2 className="text-xl font-bold flex items-center gap-2">
                        <AlertOctagon className="text-red-400 animate-pulse" />
                        Threat Center Intrusion Alerts
                    </h2>

                    <div className="space-y-4">
                        {incidents.map(inc => (
                            <div key={inc.id} className={`border p-4 rounded-xl space-y-3 ${inc.status === 'resolved' ? 'border-slate-900 bg-slate-900/10' : 'border-red-900/20 bg-red-950/10'}`}>
                                <div className="flex justify-between items-center">
                                    <div className="flex items-center gap-2">
                                        <span className={`text-[10px] font-extrabold uppercase px-2 py-0.5 rounded ${inc.severity === 'critical' ? 'bg-red-500 text-white' : inc.severity === 'high' ? 'bg-rose-500/20 text-rose-450' : 'bg-amber-500/20 text-amber-500'}`}>
                                            {inc.severity}
                                        </span>
                                        <span className="font-bold text-slate-200 font-mono text-xs">{inc.incident_type}</span>
                                    </div>
                                    <span className="text-[10px] text-slate-500">{new Date(inc.timestamp).toLocaleTimeString()}</span>
                                </div>

                                <p className="text-xs text-slate-350">{inc.description}</p>

                                <div className="flex justify-between items-center text-[10px] text-slate-500 pt-1">
                                    <span>Source IP: {inc.src_ip}</span>
                                    {inc.status === 'open' ? (
                                        <div className="flex gap-2">
                                            <button
                                                onClick={() => handleTriageIncident(inc.id, 'resolved')}
                                                className="bg-slate-850 hover:bg-slate-800 border border-slate-700 text-emerald-400 px-2 py-1 rounded"
                                            >
                                                Resolve Threat
                                            </button>
                                            <button
                                                onClick={() => handleTriageIncident(inc.id, 'false_positive')}
                                                className="text-slate-400 hover:text-slate-200 px-1 py-1"
                                            >
                                                False Positive
                                            </button>
                                        </div>
                                    ) : (
                                        <span className="text-emerald-450 font-semibold flex items-center gap-1">
                                            <CheckCircle className="h-3.5 w-3.5" /> Incident Closed ({inc.status})
                                        </span>
                                    )}
                                </div>
                            </div>
                        ))}
                    </div>
                </div>

            </div>

            {/* Grid: Secrets Vault & Session Revocation */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">

                {/* Secrets Rotation Vault */}
                <div className="border border-slate-800 bg-slate-950/60 rounded-2xl p-6 space-y-6">
                    <h2 className="text-xl font-bold flex items-center gap-2">
                        <Key className="text-red-400" />
                        Secrets Rotation Vault (KMS)
                    </h2>

                    <div className="space-y-3">
                        {secrets.map(s => (
                            <div key={s.id} className="flex flex-col sm:flex-row sm:items-center justify-between bg-slate-900/40 border border-slate-900 p-4 rounded-xl gap-4">
                                <div>
                                    <div className="text-sm font-bold text-slate-200 font-mono">{s.key}</div>
                                    <div className="flex items-center gap-3 text-xs text-slate-500 mt-1">
                                        <span>Type: {s.type}</span>
                                        <span>Version: v{s.version}</span>
                                        <span>Last: {new Date(s.last_rotated).toLocaleDateString()}</span>
                                    </div>
                                </div>
                                <button
                                    onClick={() => handleRotateSecret(s.id)}
                                    className="bg-slate-850 hover:bg-slate-800 border border-slate-705 px-3 py-1.5 rounded-lg text-xs font-semibold text-slate-200 flex items-center gap-1.5 shrink-0 transition"
                                >
                                    <RotateCw className="h-3 w-3" /> Rotate Key
                                </button>
                            </div>
                        ))}
                    </div>
                </div>

                {/* active sessions revoke management */}
                <div className="border border-slate-800 bg-slate-950/60 rounded-2xl p-6 space-y-6">
                    <h2 className="text-xl font-bold flex items-center gap-2">
                        <UserX className="text-red-400" />
                        Identity Session Security Monitor
                    </h2>

                    <div className="space-y-3">
                        {sessions.map(sess => (
                            <div key={sess.id} className="flex justify-between items-center bg-slate-900/40 border border-slate-900 p-4 rounded-xl">
                                <div>
                                    <div className="text-sm font-bold text-slate-200">{sess.device}</div>
                                    <div className="flex items-center gap-3 text-[11px] text-slate-500 mt-1">
                                        <span>IP: {sess.ip}</span>
                                        <span>Location: {sess.location}</span>
                                    </div>
                                </div>

                                <div className="flex items-center gap-3">
                                    <span className="text-xs text-slate-450">{sess.last_active}</span>
                                    <button
                                        onClick={() => handleRevokeSession(sess.id)}
                                        className="hover:text-red-400 text-slate-500 transition"
                                        title="Terminate Session immediately"
                                    >
                                        <UserX className="h-4.5 w-4.5" />
                                    </button>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>

            </div>

        </div>
    );
}
