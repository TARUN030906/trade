'use client';

import React, { useState, useEffect } from 'react';
import AlertCenter from '../../../components/alerts/AlertCenter';
import RuleBuilder from '../../../components/alerts/RuleBuilder';
import ScreenerBuilder from '../../../components/alerts/ScreenerBuilder';
import { AlertConfig, AlertOccurrence, AlertPriority, AlertStatus } from '../../../types/alert';

export default function AlertsPage() {
    const [configs, setConfigs] = useState<AlertConfig[]>([]);
    const [occurrences, setOccurrences] = useState<AlertOccurrence[]>([]);
    const [activeTab, setActiveTab] = useState<'CENTER' | 'SCREENERS' | 'BUILDER'>('CENTER');

    // Load alert configs and history triggers on startup
    useEffect(() => {
        fetchConfigs();
        fetchHistory();

        // Setup live evaluations checking loop locally (since backend simulation is event-driven)
        const interval = setInterval(() => {
            // Simulate dummy evaluations to generate occurrences
            simulateTriggerOccurrence();
        }, 12000);

        return () => clearInterval(interval);
    }, []);

    const fetchConfigs = async () => {
        try {
            const res = await fetch('/api/alerts/configs');
            if (res.ok) {
                const data = await res.json();
                setConfigs(data);
            } else {
                // Mock fallback if service isn't running
                setConfigs([
                    {
                        id: 'mock-config-1',
                        name: 'RSI Crossover Overbought',
                        expression: 'RSI_14 CROSSOVER 70',
                        priority: 'HIGH',
                        channels: ['IN_APP'],
                        snooze_seconds: 60,
                        status: 'CREATED',
                        created_at: Date.now() / 1000,
                        updated_at: Date.now() / 1000
                    },
                    {
                        id: 'mock-config-2',
                        name: 'Option High PCR Extreme',
                        expression: 'PCR > 1.4',
                        priority: 'CRITICAL',
                        channels: ['IN_APP', 'EMAIL'],
                        snooze_seconds: 300,
                        status: 'CREATED',
                        created_at: Date.now() / 1000,
                        updated_at: Date.now() / 1000
                    }
                ]);
            }
        } catch {
            // Catch network errs
        }
    };

    const fetchHistory = async () => {
        try {
            const res = await fetch('/api/alerts/history');
            if (res.ok) {
                const data = await res.json();
                setOccurrences(data);
            } else {
                // Fallback default mock occurrences
                setOccurrences([
                    {
                        id: 'mock-occ-1',
                        alert_config_id: 'mock-config-1',
                        evaluation_result: {
                            evaluation_id: 'eval-1',
                            rule_id: 'mock-config-1',
                            rule_version: '1.0.0',
                            instruments: ['BTCUSDT'],
                            timeframes: ['15m'],
                            status: 'TRIGGERED',
                            triggered_conditions: ['RSI_14 CROSSOVER 70'],
                            supporting_evidence: { price: 68500, rsi_14: 71.5, rsi_14_prev: 68.2 },
                            conflicting_evidence: { regime: -1 },
                            confidence: 0.75,
                            priority: 'HIGH',
                            timestamp: Date.now() / 1000 - 300,
                            metadata: { latency_ms: 1.2 }
                        },
                        triggered_at: Date.now() / 1000 - 300,
                        status: 'TRIGGERED'
                    }
                ]);
            }
        } catch {
            // Catch network errs
        }
    };

    const simulateTriggerOccurrence = () => {
        // Dynamically spawn mock occurrences for registered rules
        if (configs.length === 0) return;
        const randomConfig = configs[Math.floor(Math.random() * configs.length)];

        const newOcc: AlertOccurrence = {
            id: Math.random().toString(),
            alert_config_id: randomConfig.id,
            evaluation_result: {
                evaluation_id: Math.random().toString(),
                rule_id: randomConfig.id,
                rule_version: '1.0.0',
                instruments: ['ETHUSDT'],
                timeframes: ['1h'],
                status: 'TRIGGERED',
                triggered_conditions: [randomConfig.expression],
                supporting_evidence: { price: 3450, rsi_14: 74, pcr: 1.45, iv: 0.32 },
                conflicting_evidence: {},
                confidence: 0.95,
                priority: randomConfig.priority,
                timestamp: Date.now() / 1000,
                metadata: { latency_ms: 0.8 }
            },
            triggered_at: Date.now() / 1000,
            status: 'TRIGGERED'
        };

        setOccurrences((prev) => [newOcc, ...prev]);
    };

    const handleSaveRule = async (name: string, expression: string, priority: string) => {
        const payload = {
            name,
            expression,
            priority,
            channels: ['IN_APP'],
            snooze_seconds: 120,
            status: 'CREATED'
        };

        try {
            const res = await fetch('/api/alerts/configs', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            if (res.ok) {
                const data = await res.json();
                setConfigs((prev) => [...prev, data]);
                setActiveTab('CENTER');
            } else {
                // Fallback local append
                const mockNew: AlertConfig = {
                    id: Math.random().toString(),
                    name,
                    expression,
                    priority: priority as AlertPriority,
                    channels: ['IN_APP'],
                    snooze_seconds: 120,
                    status: 'CREATED',
                    created_at: Date.now() / 1000,
                    updated_at: Date.now() / 1000
                };
                setConfigs((prev) => [...prev, mockNew]);
                setActiveTab('CENTER');
            }
        } catch {
            // Local append
        }
    };

    const handleAcknowledge = async (occId: string) => {
        try {
            await fetch(`/api/alerts/configs/x/acknowledge?occ_id=${occId}`, { method: 'POST' });
        } catch { }

        // Update local react state
        setOccurrences((prev) =>
            prev.map((occ) => (occ.id === occId ? { ...occ, status: 'ACKNOWLEDGED' as AlertStatus } : occ))
        );
    };

    const handleSnooze = async (occId: string, seconds: number) => {
        try {
            await fetch(`/api/alerts/configs/x/snooze?occ_id=${occId}&seconds=${seconds}`, { method: 'POST' });
        } catch { }

        setOccurrences((prev) =>
            prev.map((occ) => (occ.id === occId ? { ...occ, status: 'SNOOZED' as AlertStatus } : occ))
        );
    };

    const handleDeleteConfig = async (configId: string) => {
        try {
            const res = await fetch(`/api/alerts/configs/${configId}`, { method: 'DELETE' });
            if (res.ok) {
                setConfigs((prev) => prev.filter((c) => c.id !== configId));
            }
        } catch {
            // Local delete check
            setConfigs((prev) => prev.filter((c) => c.id !== configId));
        }
    };

    return (
        <div className="space-y-6">

            {/* Header section with styling details */}
            <div className="flex justify-between items-center bg-slate-900 border border-slate-800 rounded-lg p-6 shadow-md">
                <div>
                    <h1 className="text-2xl font-extrabold text-white tracking-tight">
                        Intelligent Alerts & Scanner Platform
                    </h1>
                    <p className="text-xs text-slate-400 mt-1">
                        Real-time condition evaluation engine compiling TA, news, greeks, and portfolios without execution.
                    </p>
                </div>

                {/* Navigation Tabs */}
                <div className="flex bg-slate-950 p-1 rounded border border-slate-800 font-mono text-xs">
                    <button
                        onClick={() => setActiveTab('CENTER')}
                        className={`px-4 py-2 rounded transition uppercase font-semibold tracking-wider ${activeTab === 'CENTER'
                                ? 'bg-indigo-600 text-white shadow-md'
                                : 'text-slate-400 hover:text-slate-200'
                            }`}
                    >
                        Alert Center
                    </button>
                    <button
                        onClick={() => setActiveTab('SCREENERS')}
                        className={`px-4 py-2 rounded transition uppercase font-semibold tracking-wider ${activeTab === 'SCREENERS'
                                ? 'bg-indigo-600 text-white shadow-md'
                                : 'text-slate-400 hover:text-slate-200'
                            }`}
                    >
                        Market Scanner
                    </button>
                    <button
                        onClick={() => setActiveTab('BUILDER')}
                        className={`px-4 py-2 rounded transition uppercase font-semibold tracking-wider ${activeTab === 'BUILDER'
                                ? 'bg-indigo-600 text-white shadow-md'
                                : 'text-slate-400 hover:text-slate-200'
                            }`}
                    >
                        Rule Composer
                    </button>
                </div>
            </div>

            {activeTab === 'CENTER' && (
                <AlertCenter
                    configs={configs}
                    occurrences={occurrences}
                    onAcknowledge={handleAcknowledge}
                    onSnooze={handleSnooze}
                    onDeleteConfig={handleDeleteConfig}
                />
            )}

            {activeTab === 'SCREENERS' && <ScreenerBuilder />}

            {activeTab === 'BUILDER' && <RuleBuilder onSaveRule={handleSaveRule} />}

        </div>
    );
}
