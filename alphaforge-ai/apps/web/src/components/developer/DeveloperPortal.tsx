'use client';

import React, { useState, useEffect } from 'react';
import {
    Key,
    Webhook,
    BarChart,
    Terminal,
    Plus,
    Trash2,
    Play,
    Copy,
    Check,
    Activity,
    Clock,
    Shield,
    Cpu,
    Database,
    RefreshCw,
    ExternalLink
} from 'lucide-react';

interface APIKey {
    id: string;
    name: string;
    key_prefix: string;
    scopes: string[];
    is_active: boolean;
    expires_at: string;
}

interface WebhookSub {
    id: string;
    name: string;
    target_url: string;
    events: string[];
    is_active: boolean;
    secret_token?: string;
}

interface AnalyticsStats {
    total_requests: number;
    average_latency_ms: number;
    total_requests_throttled: number;
    active_gateway_connections: number;
}

export default function DeveloperPortal() {
    const [keys, setKeys] = useState<APIKey[]>([
        { id: '1', name: 'Algos Trader Core API', key_prefix: 'af_8be2da64', scopes: ['read:market', 'write:orders'], is_active: true, expires_at: '2026-08-22T08:00:00Z' },
        { id: '2', name: 'Mobile App Feed Sync', key_prefix: 'af_e2f4ac4a', scopes: ['read:market'], is_active: true, expires_at: '2027-01-22T08:00:00Z' }
    ]);

    const [webhooks, setWebhooks] = useState<WebhookSub[]>([
        { id: '1', name: 'Execution Signal updates', target_url: 'https://api.myfund.com/signals', events: ['order.filled', 'price.alert'], is_active: true, secret_token: 'whsec_920fca2efb72b8d0cae' }
    ]);

    const [stats, setStats] = useState<AnalyticsStats>({
        total_requests: 184920,
        average_latency_ms: 12.4,
        total_requests_throttled: 341,
        active_gateway_connections: 18
    });

    const [keyName, setKeyName] = useState('');
    const [keyScopes, setKeyScopes] = useState<string[]>(['read:market']);
    const [newRawKey, setNewRawKey] = useState<string | null>(null);

    const [whName, setWhName] = useState('');
    const [whUrl, setWhUrl] = useState('');
    const [whEvents, setWhEvents] = useState<string[]>(['order.filled']);

    const [testResult, setTestResult] = useState<any>(null);
    const [testingWebhookId, setTestingWebhookId] = useState<string | null>(null);
    const [copiedText, setCopiedText] = useState<string | null>(null);

    // Playground explorer variables
    const [endpointMethod, setEndpointMethod] = useState<'GET' | 'POST'>('GET');
    const [exploreEndpoint, setExploreEndpoint] = useState('/api/v1/market/prices/BTCUSD');
    const [exploreResponse, setExploreResponse] = useState<string>('{\n  "message": "Click Send Request to test the API Gateway proxy cache."\n}');
    const [explorerLoading, setExplorerLoading] = useState(false);

    const handleCopy = (text: string) => {
        navigator.clipboard.writeText(text);
        setCopiedText(text);
        setTimeout(() => setCopiedText(null), 2000);
    };

    const handleCreateAPIKey = (e: React.FormEvent) => {
        e.preventDefault();
        if (!keyName) return;
        const randomHex = Math.random().toString(16).substring(2, 10);
        const keySecret = Math.random().toString(16).substring(2, 18);
        const rawKey = `af_${randomHex}.${keySecret}`;

        const newKey: APIKey = {
            id: Math.random().toString(),
            name: keyName,
            key_prefix: `af_${randomHex}`,
            scopes: keyScopes,
            is_active: true,
            expires_at: new Date(Date.now() + 30 * 24 * 60 * 60 * 1000).toISOString()
        };

        setKeys([...keys, newKey]);
        setNewRawKey(rawKey);
        setKeyName('');
    };

    const handleRevokeKey = (id: string) => {
        setKeys(keys.filter(k => k.id !== id));
    };

    const handleCreateWebhook = (e: React.FormEvent) => {
        e.preventDefault();
        if (!whName || !whUrl) return;
        const sec = `whsec_${Math.random().toString(16).substring(2, 18)}`;
        const newWh: WebhookSub = {
            id: Math.random().toString(),
            name: whName,
            target_url: whUrl,
            events: whEvents,
            is_active: true,
            secret_token: sec
        };
        setWebhooks([...webhooks, newWh]);
        setWhName('');
        setWhUrl('');
    };

    const handleRevokeWebhook = (id: string) => {
        setWebhooks(webhooks.filter(w => w.id !== id));
    };

    const handleTestWebhook = (wh: WebhookSub) => {
        setTestingWebhookId(wh.id);
        setTestResult(null);
        setTimeout(() => {
            setTestResult({
                status: 'success',
                code: 200,
                latency_ms: 180,
                delivery_id: `whd_${Math.random().toString(16).substring(2, 10)}`,
                response: '{"status":"received","processed":true}'
            });
            setTestingWebhookId(null);
        }, 1500);
    };

    const handleExploreAPI = () => {
        setExplorerLoading(true);
        setTimeout(() => {
            if (exploreEndpoint.includes('/market/prices/BTCUSD')) {
                setExploreResponse(JSON.stringify({
                    symbol: "BTCUSD",
                    bid: 67123.50,
                    ask: 67124.00,
                    volume_24h: 38291.50,
                    timestamp: new Date().toISOString(),
                    cached_response: true,
                    gateway_latency_ms: 2
                }, null, 2));
            } else {
                setExploreResponse(JSON.stringify({
                    status: "success",
                    correlation_id: `corr_${Math.random().toString(16).substring(2, 10)}`,
                    rate_limit: {
                        limit: 60,
                        remaining: 59
                    },
                    data: {
                        info: "Generic API Gateway Request received successfully."
                    }
                }, null, 2));
            }
            setExplorerLoading(false);
        }, 800);
    };

    return (
        <div className="min-h-screen text-slate-100 p-6 space-y-6" style={{ background: 'linear-gradient(135deg, #090d16 0%, #030408 100%)' }}>

            {/* Header Banner */}
            <div className="flex flex-col md:flex-row md:items-center justify-between p-6 rounded-2xl border border-slate-800 bg-slate-900/40 backdrop-blur-md">
                <div>
                    <h1 className="text-3xl font-extrabold tracking-tight bg-gradient-to-r from-violet-400 to-indigo-300 bg-clip-text text-transparent">
                        Developer API & Integration Portal
                    </h1>
                    <p className="text-slate-400 text-sm mt-1">
                        Generate credentials, toggle microservice path routing, configure HMAC webhook delivery endpoints, and query live API metrics.
                    </p>
                </div>
                <div className="mt-4 md:mt-0 flex items-center space-x-3 bg-violet-500/10 border border-violet-500/20 px-4 py-2 rounded-xl">
                    <Shield className="text-violet-400 h-5 w-5" />
                    <div>
                        <div className="text-xs text-slate-400 uppercase font-semibold">Gateway Status</div>
                        <div className="text-sm font-bold text-slate-200">
                            Observability pipeline active
                        </div>
                    </div>
                </div>
            </div>

            {/* Grid: Analytics Widgets */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">

                {/* Request volume */}
                <div className="border border-slate-800 bg-slate-950/40 rounded-2xl p-5 flex items-center gap-4">
                    <div className="h-10 w-10 bg-indigo-500/15 border border-indigo-500/20 rounded-xl flex items-center justify-center shrink-0">
                        <Activity className="text-indigo-400" />
                    </div>
                    <div>
                        <div className="text-xs text-slate-400 font-semibold uppercase">API Request Volume</div>
                        <div className="text-2xl font-bold text-slate-100">{stats.total_requests.toLocaleString()}</div>
                    </div>
                </div>

                {/* Latency */}
                <div className="border border-slate-800 bg-slate-950/40 rounded-2xl p-5 flex items-center gap-4">
                    <div className="h-10 w-10 bg-emerald-500/15 border border-emerald-500/20 rounded-xl flex items-center justify-center shrink-0">
                        <Clock className="text-emerald-400 animate-pulse" />
                    </div>
                    <div>
                        <div className="text-xs text-slate-400 font-semibold uppercase">Avg Proxy Latency</div>
                        <div className="text-2xl font-bold text-slate-100">{stats.average_latency_ms} ms</div>
                    </div>
                </div>

                {/* Throttled */}
                <div className="border border-slate-800 bg-slate-950/40 rounded-2xl p-5 flex items-center gap-4">
                    <div className="h-10 w-10 bg-rose-500/15 border border-rose-500/20 rounded-xl flex items-center justify-center shrink-0">
                        <Shield className="text-rose-400" />
                    </div>
                    <div>
                        <div className="text-xs text-slate-400 font-semibold uppercase">Throttled Requests (429)</div>
                        <div className="text-2xl font-bold text-slate-100">{stats.total_requests_throttled}</div>
                    </div>
                </div>

                {/* Active Connections */}
                <div className="border border-slate-800 bg-slate-950/40 rounded-2xl p-5 flex items-center gap-4">
                    <div className="h-10 w-10 bg-amber-500/15 border border-amber-500/20 rounded-xl flex items-center justify-center shrink-0">
                        <Cpu className="text-amber-400" />
                    </div>
                    <div>
                        <div className="text-xs text-slate-400 font-semibold uppercase">Active Connections</div>
                        <div className="text-2xl font-bold text-slate-100">{stats.active_gateway_connections} WebSockets</div>
                    </div>
                </div>

            </div>

            {/* Grid: Credentials & Webhooks manager */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">

                {/* API Credentials */}
                <div className="border border-slate-800 bg-slate-950/60 rounded-2xl p-6 space-y-6">
                    <div className="flex justify-between items-center">
                        <h2 className="text-xl font-bold flex items-center gap-2">
                            <Key className="text-violet-400" />
                            API Key Credentials Self-Service
                        </h2>
                        <span className="text-[10px] bg-slate-850 px-2 py-0.5 rounded-md border border-slate-700 text-slate-350 font-medium">
                            Rate Limit Tier: Basic
                        </span>
                    </div>

                    <form onSubmit={handleCreateAPIKey} className="space-y-4 rounded-xl border border-slate-900 bg-slate-900/30 p-4">
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                            <div className="space-y-1">
                                <label className="text-xs font-semibold text-slate-400 uppercase">Credential Label</label>
                                <input
                                    type="text"
                                    placeholder="e.g. Backtest Executor API"
                                    value={keyName}
                                    onChange={(e) => setKeyName(e.target.value)}
                                    className="w-full bg-slate-900 border border-slate-800 rounded-xl px-3 py-2 text-sm text-slate-200 focus:outline-none focus:border-violet-500"
                                />
                            </div>
                            <div className="space-y-1">
                                <label className="text-xs font-semibold text-slate-400 uppercase">OAuth Scopes</label>
                                <select
                                    multiple
                                    value={keyScopes}
                                    onChange={(e) => setKeyScopes(Array.from(e.target.selectedOptions, option => option.value))}
                                    className="w-full bg-slate-900 border border-slate-800 rounded-xl px-3 py-1.5 text-sm text-slate-200 focus:outline-none focus:border-violet-500 h-10 select-style"
                                >
                                    <option value="read:market">read:market (Prices queries)</option>
                                    <option value="write:orders">write:orders (Order actions)</option>
                                    <option value="read:analytics">read:analytics (MRR/ARR metrics)</option>
                                </select>
                            </div>
                        </div>
                        <button
                            type="submit"
                            className="w-full bg-gradient-to-r from-violet-500 to-indigo-600 hover:from-violet-400 hover:to-indigo-500 text-slate-100 font-bold py-2.5 rounded-xl transition"
                        >
                            Generate Developer API Key
                        </button>
                    </form>

                    {/* Newly created raw key display alert */}
                    {newRawKey && (
                        <div className="p-4 rounded-xl bg-amber-500/10 border border-amber-500/20 space-y-2">
                            <div className="text-xs text-amber-400 font-bold flex items-center gap-1">
                                <Shield className="h-4 w-4" />
                                KEY CREATED SUCCESSFULLY. COPY NOW - IT WILL NEVER BE SHOWN AGAIN.
                            </div>
                            <div className="flex gap-2 bg-slate-900 px-3 py-2 rounded-lg border border-slate-850 justify-between items-center text-sm font-mono text-slate-200">
                                <span className="truncate">{newRawKey}</span>
                                <button
                                    onClick={() => handleCopy(newRawKey)}
                                    className="text-slate-400 hover:text-slate-200 transition shrink-0"
                                >
                                    {copiedText === newRawKey ? <Check className="text-emerald-400 h-4 w-4" /> : <Copy className="h-4 w-4" />}
                                </button>
                            </div>
                        </div>
                    )}

                    {/* Keys list */}
                    <div className="space-y-3">
                        <div className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Active Credentials</div>
                        {keys.map((key) => (
                            <div key={key.id} className="flex justify-between items-center bg-slate-900/40 border border-slate-900 px-4 py-3 rounded-xl">
                                <div>
                                    <div className="text-sm font-bold text-slate-200">{key.name}</div>
                                    <div className="flex items-center gap-3 text-xs text-slate-450 mt-1">
                                        <span className="font-mono bg-slate-850 px-2 py-0.5 rounded border border-slate-800">{key.key_prefix}.***</span>
                                        <span>Scopes: {key.scopes.join(', ')}</span>
                                    </div>
                                </div>
                                <button
                                    onClick={() => handleRevokeKey(key.id)}
                                    className="text-slate-400 hover:text-rose-400 transition"
                                    title="Revoke and delete API Key"
                                >
                                    <Trash2 className="h-4 w-4" />
                                </button>
                            </div>
                        ))}
                    </div>

                </div>

                {/* Webhooks Manager */}
                <div className="border border-slate-800 bg-slate-950/60 rounded-2xl p-6 space-y-6">
                    <h2 className="text-xl font-bold flex items-center gap-2">
                        <Webhook className="text-violet-400" />
                        HMAC Webhook Subscriptions Registry
                    </h2>

                    <form onSubmit={handleCreateWebhook} className="space-y-4 rounded-xl border border-slate-900 bg-slate-900/30 p-4">
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                            <div className="space-y-1">
                                <label className="text-xs font-semibold text-slate-400 uppercase">Subscription Name</label>
                                <input
                                    type="text"
                                    placeholder="e.g. Signal endpoint"
                                    value={whName}
                                    onChange={(e) => setWhName(e.target.value)}
                                    className="w-full bg-slate-900 border border-slate-800 rounded-xl px-3 py-2 text-sm text-slate-200 focus:outline-none focus:border-violet-500"
                                />
                            </div>
                            <div className="space-y-1">
                                <label className="text-xs font-semibold text-slate-400 uppercase">Endpoint Destination URL</label>
                                <input
                                    type="url"
                                    placeholder="https://api.myfund.com/signals"
                                    value={whUrl}
                                    onChange={(e) => setWhUrl(e.target.value)}
                                    className="w-full bg-slate-900 border border-slate-800 rounded-xl px-3 py-2 text-sm text-slate-200 focus:outline-none focus:border-violet-500"
                                />
                            </div>
                        </div>
                        <button
                            type="submit"
                            className="w-full bg-gradient-to-r from-violet-500 to-indigo-600 hover:from-violet-400 hover:to-indigo-500 text-slate-100 font-bold py-2.5 rounded-xl transition"
                        >
                            Add Webhook Subscription
                        </button>
                    </form>

                    {/* Webhooks list */}
                    <div className="space-y-3">
                        <div className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Subscribed Webhooks</div>
                        {webhooks.map((wh) => (
                            <div key={wh.id} className="border border-slate-900 bg-slate-900/40 p-4 rounded-xl space-y-3">
                                <div className="flex justify-between items-center">
                                    <div>
                                        <span className="text-sm font-bold text-slate-200">{wh.name}</span>
                                        <p className="text-xs font-mono text-slate-450 mt-1 truncate max-w-xs">{wh.target_url}</p>
                                    </div>
                                    <div className="flex items-center gap-2">
                                        <button
                                            onClick={() => handleTestWebhook(wh)}
                                            disabled={testingWebhookId === wh.id}
                                            className="bg-slate-850 hover:bg-slate-800 border border-slate-700 text-slate-200 hover:text-emerald-400 px-3 py-1 rounded-lg text-xs font-semibold transition flex items-center gap-1"
                                        >
                                            {testingWebhookId === wh.id ? 'Testing...' : (
                                                <>
                                                    <Play className="h-3 w-3" /> Test Webhook
                                                </>
                                            )}
                                        </button>
                                        <button
                                            onClick={() => handleRevokeWebhook(wh.id)}
                                            className="text-slate-400 hover:text-rose-450 transition"
                                        >
                                            <Trash2 className="h-4 w-4" />
                                        </button>
                                    </div>
                                </div>

                                {wh.secret_token && (
                                    <div className="flex justify-between items-center text-[11px] bg-slate-950 px-3 py-1.5 rounded-lg border border-slate-900">
                                        <span className="text-slate-500 font-mono">Signing Secret: {wh.secret_token}</span>
                                        <button onClick={() => handleCopy(wh.secret_token!)} className="text-slate-400 hover:text-slate-200">
                                            {copiedText === wh.secret_token ? <Check className="text-emerald-400 h-3 w-3" /> : <Copy className="h-3 w-3" />}
                                        </button>
                                    </div>
                                )}

                                {/* Test results check */}
                                {wh.id === (testResult && wh.id) && (
                                    <div className="p-3 bg-slate-900 border border-emerald-900/20 rounded-lg text-xs space-y-2">
                                        <div className="flex justify-between text-[11px]">
                                            <span className="font-bold text-emerald-400 flex items-center gap-1">
                                                <Check className="h-3.5 w-3.5" /> Webhook test completed
                                            </span>
                                            <span className="text-slate-400">Response Code: {testResult.code} ({testResult.latency_ms}ms)</span>
                                        </div>
                                        <pre className="p-2 bg-slate-950 rounded text-slate-400 font-mono text-[10px] overflow-x-auto">
                                            {testResult.response}
                                        </pre>
                                    </div>
                                )}
                            </div>
                        ))}
                    </div>

                </div>

            </div>

            {/* API Explorer Play ground */}
            <div className="border border-slate-800 bg-slate-950/60 rounded-2xl p-6 space-y-6">
                <h2 className="text-xl font-bold flex items-center gap-2">
                    <Terminal className="text-violet-400" />
                    Interactive API Explorer Playground
                </h2>

                <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

                    <div className="lg:col-span-1 space-y-4">
                        <div className="space-y-1">
                            <label className="text-xs font-semibold text-slate-400 uppercase">HTTP Method</label>
                            <select
                                value={endpointMethod}
                                onChange={(e: any) => setEndpointMethod(e.target.value)}
                                className="w-full bg-slate-900 border border-slate-800 rounded-xl px-3 py-2 text-sm text-slate-200 focus:outline-none focus:border-violet-500 h-10 select-style"
                            >
                                <option value="GET">GET (Query resources)</option>
                                <option value="POST">POST (Submit records)</option>
                            </select>
                        </div>

                        <div className="space-y-1">
                            <label className="text-xs font-semibold text-slate-400 uppercase">Target endpoint Path</label>
                            <input
                                type="text"
                                value={exploreEndpoint}
                                onChange={(e) => setExploreEndpoint(e.target.value)}
                                className="w-full bg-slate-900 border border-slate-800 rounded-xl px-3 py-2.5 text-sm text-slate-200 focus:outline-none focus:border-violet-500 font-mono"
                            />
                        </div>

                        <button
                            onClick={handleExploreAPI}
                            disabled={explorerLoading}
                            className="w-full bg-gradient-to-r from-indigo-500 to-violet-600 hover:from-indigo-400 hover:to-violet-500 text-slate-100 font-bold py-2.5 rounded-xl transition flex justify-center items-center gap-2"
                        >
                            {explorerLoading ? 'Invoking API proxy...' : (
                                <>
                                    <Play className="h-4 w-4" /> Send Request
                                </>
                            )}
                        </button>
                    </div>

                    <div className="lg:col-span-2 space-y-1">
                        <label className="text-xs font-semibold text-slate-400 uppercase">JSON Proxy Response</label>
                        <pre
                            className="w-full bg-slate-950 border border-slate-900 rounded-xl p-4 text-xs font-mono text-slate-350 min-h-[160px] max-h-[300px] overflow-y-auto"
                        >
                            <code>{exploreResponse}</code>
                        </pre>
                    </div>

                </div>
            </div>

        </div>
    );
}
