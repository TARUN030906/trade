'use client';

import React, { useEffect, useState } from 'react';
import { OMSOrder, ExecutionReport, SimulationSettings, OrderStatus } from '../../types/oms';

interface OMSAdminDashboardProps {
    portfolioId?: string;
}

export const OMSAdminDashboard: React.FC<OMSAdminDashboardProps> = ({
    portfolioId = 'default_portfolio'
}) => {
    const [activeOrders, setActiveOrders] = useState<OMSOrder[]>([]);
    const [historicalOrders, setHistoricalOrders] = useState<OMSOrder[]>([]);
    const [executions, setExecutions] = useState<ExecutionReport[]>([]);

    // Real-time connections
    const [brokerHealth, setBrokerHealth] = useState<Record<string, any>>({});
    const [simSettings, setSimSettings] = useState<SimulationSettings>({
        enabled: true,
        latency_min_ms: 50,
        latency_max_ms: 200,
        slippage_rate_pct: 0.05,
        fee_rate_pct: 0.02,
        match_partial: true,
        random_rejections: false,
    });

    const [wsStatus, setWsStatus] = useState<'CONNECTING' | 'CONNECTED' | 'DISCONNECTED'>('DISCONNECTED');
    const [isSavingConfig, setIsSavingConfig] = useState(false);

    // Fetch initial data
    const fetchData = async () => {
        try {
            // 1. Fetch Orders
            const orderRes = await fetch(`/api/oms/orders?portfolio_id=${portfolioId}`);
            if (orderRes.ok) {
                const data = await orderRes.json();
                setActiveOrders(data.active || []);
                setHistoricalOrders(data.historical || []);
            }

            // 2. Fetch Brokers
            const brokerRes = await fetch('/api/oms/brokers');
            if (brokerRes.ok) {
                setBrokerHealth(await brokerRes.json());
            }

            // 3. Fetch Simulator config
            const simRes = await fetch('/api/oms/simulator/config');
            if (simRes.ok) {
                setSimSettings(await simRes.json());
            }
        } catch (err) {
            console.error('Error fetching OMS admin dashboard metrics:', err);
        }
    };

    useEffect(() => {
        fetchData();

        // Setup Websocket event loop
        const wsPrefix = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const wsUrl = `${wsPrefix}//${window.location.host}/api/oms/events`;

        let socket: WebSocket;
        const connectWS = () => {
            setWsStatus('CONNECTING');
            socket = new WebSocket(wsUrl);

            socket.onopen = () => {
                setWsStatus('CONNECTED');
            };

            socket.onmessage = (event) => {
                try {
                    const report = JSON.parse(event.data);

                    if (report.type === 'ping') return;

                    // Received Execution Report! Update lists
                    const typedReport = report as ExecutionReport;

                    // Append executions
                    setExecutions((prev) => [typedReport, ...prev].slice(0, 50));

                    // Trigger refresh of orders list
                    fetchData();
                } catch (e) {
                    console.error('Error parsing live WS execution report:', e);
                }
            };

            socket.onerror = () => {
                setWsStatus('DISCONNECTED');
            };

            socket.onclose = () => {
                setWsStatus('DISCONNECTED');
                // Retry connection after 5 seconds
                setTimeout(connectWS, 5000);
            };
        };

        connectWS();

        return () => {
            if (socket) socket.close();
        };
    }, [portfolioId]);

    const handleCancelOrder = async (orderId: string) => {
        try {
            const res = await fetch(`/api/oms/order/${orderId}`, {
                method: 'DELETE',
            });
            if (res.ok) {
                fetchData();
            }
        } catch (err) {
            console.error('Failed to cancel order:', err);
        }
    };

    const handleSaveSimConfig = async (e: React.FormEvent) => {
        e.preventDefault();
        setIsSavingConfig(true);
        try {
            const res = await fetch('/api/oms/simulator/config', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(simSettings),
            });
            if (res.ok) {
                alert('Simulator configuration saved successfully!');
            }
        } catch (err) {
            console.error('Failed to configure simulator:', err);
        } finally {
            setIsSavingConfig(false);
        }
    };

    return (
        <div className="space-y-6 text-white pb-12">
            {/* Top Banner Status */}
            <div className="flex flex-wrap justify-between items-center bg-slate-900/60 border border-slate-800 p-4 rounded-xl gap-4">
                <div>
                    <h1 className="text-2xl font-bold tracking-wide">OMS Execution Control Room</h1>
                    <p className="text-xs text-slate-400">Manage real-time execution interfaces and simulation models</p>
                </div>
                <div className="flex items-center gap-4">
                    <div className="flex items-center gap-2">
                        <span className="text-slate-400 text-xs font-semibold uppercase">Feed Stream:</span>
                        <span
                            className={`h-2.5 w-2.5 rounded-full ${wsStatus === 'CONNECTED'
                                    ? 'bg-emerald-500 animate-pulse'
                                    : wsStatus === 'CONNECTING'
                                        ? 'bg-amber-500'
                                        : 'bg-rose-500'
                                }`}
                        />
                        <span className="text-xs font-medium uppercase text-slate-300">{wsStatus}</span>
                    </div>
                    <button
                        onClick={fetchData}
                        className="bg-slate-800 hover:bg-slate-700 text-slate-200 px-3 py-1.5 rounded-lg text-xs font-semibold border border-slate-750 transition-all"
                    >
                        Refresh Data
                    </button>
                </div>
            </div>

            {/* Grid: Simulator Settings + Broker Health */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                {/* Simulator controls */}
                <div className="lg:col-span-2 bg-slate-900/80 border border-slate-850 backdrop-blur-md rounded-xl p-6">
                    <h3 className="text-lg font-semibold mb-4 text-slate-200 border-b border-slate-800 pb-2">
                        Simulator Engine Settings
                    </h3>
                    <form onSubmit={handleSaveSimConfig} className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        <div className="flex items-center justify-between col-span-2 bg-slate-950 p-3 rounded-lg border border-slate-850">
                            <div>
                                <span className="font-semibold text-sm">Enable Simulation Mode</span>
                                <p className="text-xs text-slate-400">Routes orders to execution simulator instead of live adapter API.</p>
                            </div>
                            <input
                                type="checkbox"
                                checked={simSettings.enabled}
                                onChange={(e) => setSimSettings({ ...simSettings, enabled: e.target.checked })}
                                className="h-5 w-5 rounded bg-slate-950 border-slate-800 text-emerald-500 outline-none"
                            />
                        </div>

                        <div>
                            <label className="block text-xs font-semibold text-slate-400 uppercase mb-1">
                                Min Latency Delay ({simSettings.latency_min_ms} ms)
                            </label>
                            <input
                                type="range"
                                min="0"
                                max="1000"
                                step="10"
                                value={simSettings.latency_min_ms}
                                onChange={(e) => setSimSettings({ ...simSettings, latency_min_ms: parseInt(e.target.value) })}
                                className="w-full accent-emerald-500 cursor-pointer"
                            />
                        </div>

                        <div>
                            <label className="block text-xs font-semibold text-slate-400 uppercase mb-1">
                                Max Latency Delay ({simSettings.latency_max_ms} ms)
                            </label>
                            <input
                                type="range"
                                min="0"
                                max="2000"
                                step="10"
                                value={simSettings.latency_max_ms}
                                onChange={(e) => setSimSettings({ ...simSettings, latency_max_ms: parseInt(e.target.value) })}
                                className="w-full accent-emerald-500 cursor-pointer"
                            />
                        </div>

                        <div>
                            <label className="block text-xs font-semibold text-slate-400 uppercase mb-1">
                                Slippage (BPS: {simSettings.slippage_rate_pct}%)
                            </label>
                            <input
                                type="number"
                                step="0.01"
                                min="0"
                                value={simSettings.slippage_rate_pct}
                                onChange={(e) => setSimSettings({ ...simSettings, slippage_rate_pct: parseFloat(e.target.value) || 0 })}
                                className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-sm text-white focus:border-slate-650"
                            />
                        </div>

                        <div>
                            <label className="block text-xs font-semibold text-slate-400 uppercase mb-1">
                                Commission Fee (BPS: {simSettings.fee_rate_pct}%)
                            </label>
                            <input
                                type="number"
                                step="0.01"
                                min="0"
                                value={simSettings.fee_rate_pct}
                                onChange={(e) => setSimSettings({ ...simSettings, fee_rate_pct: parseFloat(e.target.value) || 0 })}
                                className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-sm text-white focus:border-slate-650"
                            />
                        </div>

                        <div className="flex items-center gap-2">
                            <input
                                type="checkbox"
                                checked={simSettings.match_partial}
                                onChange={(e) => setSimSettings({ ...simSettings, match_partial: e.target.checked })}
                                className="h-4 w-4 bg-slate-950 text-emerald-500 rounded border-slate-800"
                            />
                            <span className="text-xs font-medium text-slate-300">Allow Partial Matches</span>
                        </div>

                        <div className="flex items-center gap-2">
                            <input
                                type="checkbox"
                                checked={simSettings.random_rejections}
                                onChange={(e) => setSimSettings({ ...simSettings, random_rejections: e.target.checked })}
                                className="h-4 w-4 bg-slate-950 text-emerald-500 rounded border-slate-800"
                            />
                            <span className="text-xs font-medium text-slate-300">Simulate Random Rejections (0.5%)</span>
                        </div>

                        <div className="col-span-2 pt-2">
                            <button
                                type="submit"
                                disabled={isSavingConfig}
                                className="bg-emerald-600 hover:bg-emerald-555 text-white font-bold py-2 rounded-lg text-sm transition-all w-full"
                            >
                                {isSavingConfig ? 'Saving...' : 'APPLY CONFIGURATION'}
                            </button>
                        </div>
                    </form>
                </div>

                {/* Broker adaptor status */}
                <div className="bg-slate-900/80 border border-slate-850 backdrop-blur-md rounded-xl p-6">
                    <h3 className="text-lg font-semibold mb-4 text-slate-200 border-b border-slate-800 pb-2">
                        Broker Adaptors Status
                    </h3>
                    <div className="space-y-4">
                        {Object.entries(brokerHealth).map(([brokerKey, details]: [string, any]) => (
                            <div key={brokerKey} className="bg-slate-950 p-4 rounded-lg border border-slate-850 space-y-2">
                                <div className="flex items-center justify-between">
                                    <span className="font-bold text-sm text-slate-200 uppercase">{brokerKey.replace('_', ' ')}</span>
                                    <span
                                        className={`px-2 py-0.5 rounded text-[10px] font-bold ${details.status === 'HEALTHY'
                                                ? 'bg-emerald-950/80 text-emerald-400 border border-emerald-900'
                                                : 'bg-rose-950/80 text-rose-455 border border-rose-900'
                                            }`}
                                    >
                                        {details.status}
                                    </span>
                                </div>
                                <div className="grid grid-cols-2 gap-2 text-xs text-slate-400">
                                    <div>Latency: <span className="text-slate-200 font-semibold">{details.latency_ms} ms</span></div>
                                    <div>Ping: <span className="text-slate-200 font-semibold">Active</span></div>
                                </div>
                            </div>
                        ))}

                        {Object.keys(brokerHealth).length === 0 && (
                            <div className="text-slate-400 text-xs text-center py-6">
                                No broker adapters are currently active.
                            </div>
                        )}
                    </div>
                </div>
            </div>

            {/* Tables: Open Orders */}
            <div className="bg-slate-900/80 border border-slate-850 backdrop-blur-md rounded-xl p-6">
                <h3 className="text-lg font-semibold mb-4 text-slate-200 border-b border-slate-800 pb-2">
                    Open Positions & Pending Orders ({activeOrders.length})
                </h3>
                <div className="overflow-x-auto">
                    <table className="w-full text-slate-350 text-sm text-left">
                        <thead className="bg-slate-950 text-slate-400 uppercase text-xs">
                            <tr>
                                <th className="px-4 py-3">SYMBOL</th>
                                <th className="px-4 py-3">SIDE</th>
                                <th className="px-4 py-3">TYPE</th>
                                <th className="px-4 py-3">QTY</th>
                                <th className="px-4 py-3">PRICE</th>
                                <th className="px-4 py-3">STATUS</th>
                                <th className="px-4 py-3">BROKER</th>
                                <th className="px-4 py-3 text-right">ACTION</th>
                            </tr>
                        </thead>
                        <tbody>
                            {activeOrders.map((ord) => (
                                <tr key={ord.id} className="border-b border-slate-850 hover:bg-slate-950/50">
                                    <td className="px-4 py-3 font-semibold text-slate-100">{ord.symbol}</td>
                                    <td className="px-4 py-3">
                                        <span className={`px-2 py-0.5 rounded text-xs font-bold ${ord.side === 'BUY' ? 'bg-emerald-950/60 text-emerald-400' : 'bg-rose-950/60 text-rose-400'}`}>
                                            {ord.side}
                                        </span>
                                    </td>
                                    <td className="px-4 py-3 text-xs">{ord.type}</td>
                                    <td className="px-4 py-3 font-medium text-slate-200">
                                        {ord.filled_quantity} / {ord.quantity}
                                    </td>
                                    <td className="px-4 py-3 font-mono">{ord.price ? `$${ord.price.toFixed(2)}` : 'Market'}</td>
                                    <td className="px-4 py-3">
                                        <span className="text-amber-500 font-semibold text-xs animate-pulse uppercase">{ord.status}</span>
                                    </td>
                                    <td className="px-4 py-3 text-xs text-slate-411">{ord.broker_id}</td>
                                    <td className="px-4 py-3 text-right">
                                        <button
                                            onClick={() => handleCancelOrder(ord.id)}
                                            className="bg-rose-900/60 hover:bg-rose-800 text-rose-222 border border-rose-800 px-3 py-1 rounded text-xs transition-all font-semibold"
                                        >
                                            Cancel
                                        </button>
                                    </td>
                                </tr>
                            ))}

                            {activeOrders.length === 0 && (
                                <tr>
                                    <td colSpan={8} className="text-center py-6 text-slate-500 text-xs">
                                        No active queued or pending orders found.
                                    </td>
                                </tr>
                            )}
                        </tbody>
                    </table>
                </div>
            </div>

            {/* Grid: Executions Logs & Historical Orders */}
            <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
                {/* Execution Reports Logs Timeline */}
                <div className="bg-slate-900/80 border border-slate-850 backdrop-blur-md rounded-xl p-6">
                    <h3 className="text-lg font-semibold mb-4 text-slate-200 border-b border-slate-800 pb-2">
                        Execution Report Streams (Standardized Logs)
                    </h3>
                    <div className="space-y-4 max-h-[400px] overflow-y-auto pr-2">
                        {executions.map((exec) => (
                            <div key={exec.execution_id} className="bg-slate-950 p-3 rounded-lg border border-slate-850 flex justify-between items-center">
                                <div className="space-y-1">
                                    <div className="flex items-center gap-2">
                                        <span className={`font-bold text-xs ${exec.side === 'BUY' ? 'text-emerald-400' : 'text-rose-400'}`}>
                                            {exec.side}
                                        </span>
                                        <span className="text-sm font-semibold text-slate-100">{exec.instrument}</span>
                                        <span className="text-[10px] text-slate-500 font-mono">#{exec.execution_id}</span>
                                    </div>
                                    <div className="text-xs text-slate-400">
                                        Filled: <span className="text-slate-200 font-semibold">{exec.filled_quantity}</span> at <span className="text-slate-200 font-semibold">${exec.last_fill_price.toFixed(2)}</span>
                                    </div>
                                    <div className="text-[10px] text-slate-500">
                                        Latency: {exec.execution_latency_ms.toFixed(1)} ms | Broker: {exec.broker_id}
                                    </div>
                                </div>

                                <div className="text-right">
                                    <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${exec.status === 'FILLED' ? 'bg-emerald-950/80 text-emerald-450 border border-emerald-900' : 'bg-slate-900 text-slate-400 border border-slate-800'}`}>
                                        {exec.status}
                                    </span>
                                    <div className="text-[10px] text-slate-400 mt-1">
                                        Comms: ${exec.commission.toFixed(2)} | Slip: ${exec.slippage.toFixed(2)}
                                    </div>
                                </div>
                            </div>
                        ))}

                        {executions.length === 0 && (
                            <div className="text-center py-12 text-slate-500 text-xs">
                                Waiting for WebSocket execution reports... Submit an order to trigger stream actions.
                            </div>
                        )}
                    </div>
                </div>

                {/* Historical Orders List */}
                <div className="bg-slate-900/80 border border-slate-850 backdrop-blur-md rounded-xl p-6">
                    <h3 className="text-lg font-semibold mb-4 text-slate-200 border-b border-slate-805 pb-2">
                        Historical Orders ({historicalOrders.length})
                    </h3>
                    <div className="overflow-x-auto max-h-[400px]">
                        <table className="w-full text-slate-350 text-sm text-left">
                            <thead className="bg-slate-950 text-slate-400 uppercase text-xs">
                                <tr>
                                    <th className="px-3 py-2.5">SYMBOL</th>
                                    <th className="px-3 py-2.5">SIDE</th>
                                    <th className="px-3 py-2.5">TYPE</th>
                                    <th className="px-3 py-2.5">QTY</th>
                                    <th className="px-3 py-2.5">AVG PRICE</th>
                                    <th className="px-3 py-2.5">STATUS</th>
                                </tr>
                            </thead>
                            <tbody>
                                {historicalOrders.map((ord) => (
                                    <tr key={ord.id} className="border-b border-slate-850 hover:bg-slate-950/50">
                                        <td className="px-3 py-2.5 font-semibold text-slate-100">{ord.symbol}</td>
                                        <td className="px-3 py-2.5">
                                            <span className={`px-1.5 py-0.5 rounded text-[10px] font-bold ${ord.side === 'BUY' ? 'bg-emerald-950/60 text-emerald-400' : 'bg-rose-950/60 text-rose-400'}`}>
                                                {ord.side}
                                            </span>
                                        </td>
                                        <td className="px-3 py-2.5 text-xs">{ord.type}</td>
                                        <td className="px-3 py-2.5 font-medium text-slate-200">
                                            {ord.filled_quantity} / {ord.quantity}
                                        </td>
                                        <td className="px-3 py-2.5 font-mono">${(ord.price || 150).toFixed(2)}</td>
                                        <td className="px-3 py-2.5">
                                            <span className={`text-xs font-semibold ${ord.status === 'FILLED' ? 'text-emerald-400' : ord.status === 'REJECTED' ? 'text-rose-500' : 'text-slate-400'}`}>
                                                {ord.status}
                                            </span>
                                        </td>
                                    </tr>
                                ))}

                                {historicalOrders.length === 0 && (
                                    <tr>
                                        <td colSpan={6} className="text-center py-6 text-slate-500 text-xs">
                                            No historical orders recorded yet.
                                        </td>
                                    </tr>
                                )}
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>
        </div>
    );
};
