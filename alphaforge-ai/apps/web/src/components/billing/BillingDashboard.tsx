'use client';

import React, { useState, useEffect } from 'react';
import {
    CreditCard,
    CheckCircle,
    AlertCircle,
    TrendingUp,
    Users,
    Layers,
    Cpu,
    Database,
    Play,
    FileText,
    Lock,
    RefreshCw,
    DollarSign,
    Clock,
    Check,
    Activity
} from 'lucide-react';

interface Plan {
    id: string;
    name: string;
    code: string;
    pricing: Record<string, number>;
    features: string[];
    quotas: Record<string, number>;
}

interface Invoice {
    id: string;
    invoice_number: string;
    amount: number;
    currency: string;
    status: string;
    created_at: string;
    payment_method?: string;
}

interface EntitlementSnapshot {
    active_plan: string;
    license_type: string;
    seat_allocation: number;
    enabled_features: string[];
    usage_quotas: Record<string, number>;
    current_usage: Record<string, number>;
    billing_status: string;
    trial_status: string;
    expiration_date?: string;
    last_payment_status: string;
}

export default function BillingDashboard() {
    const [plans, setPlans] = useState<Plan[]>([
        {
            id: '1',
            name: 'Free Starter',
            code: 'free',
            pricing: { monthly: 0, annual: 0 },
            features: ['market_data', 'reports'],
            quotas: { api_calls_limit: 1000, storage_limit_gb: 1, ai_requests_limit: 5, workflows_limit: 1 }
        },
        {
            id: '2',
            name: 'Individual Pro',
            code: 'individual',
            pricing: { monthly: 29, annual: 290 },
            features: ['market_data', 'reports', 'ai_features', 'api_access'],
            quotas: { api_calls_limit: 10000, storage_limit_gb: 10, ai_requests_limit: 100, workflows_limit: 10 }
        },
        {
            id: '3',
            name: 'Professional Team',
            code: 'professional',
            pricing: { monthly: 99, annual: 990 },
            features: ['market_data', 'reports', 'ai_features', 'api_access', 'ml_platform', 'replay', 'backtesting', 'plugins'],
            quotas: { api_calls_limit: 100000, storage_limit_gb: 50, ai_requests_limit: 1000, workflows_limit: 100 }
        },
        {
            id: '4',
            name: 'Enterprise Global',
            code: 'enterprise',
            pricing: { monthly: 499, annual: 4990 },
            features: ['market_data', 'reports', 'ai_features', 'api_access', 'ml_platform', 'replay', 'backtesting', 'plugins', 'workspaces', 'premium_analytics'],
            quotas: { api_calls_limit: 1000000, storage_limit_gb: 500, ai_requests_limit: 10000, workflows_limit: 1000 }
        }
    ]);

    const [snapshot, setSnapshot] = useState<EntitlementSnapshot>({
        active_plan: 'professional',
        license_type: 'seat_based',
        seat_allocation: 5,
        enabled_features: ['market_data', 'reports', 'ai_features', 'api_access', 'ml_platform', 'replay', 'backtesting', 'plugins'],
        usage_quotas: { api_calls_limit: 100000, storage_limit_gb: 50, ai_requests_limit: 1000, workflows_limit: 100 },
        current_usage: { api_calls: 38290, storage_limit_gb: 18, ai_requests: 420, workflows: 22 },
        billing_status: 'monthly',
        trial_status: 'not_trialing',
        expiration_date: '2026-08-22T12:00:00Z',
        last_payment_status: 'paid'
    });

    const [invoices, setInvoices] = useState<Invoice[]>([
        { id: '1', invoice_number: 'INV-2026-0032', amount: 99.00, currency: 'USD', status: 'paid', created_at: '2026-07-22T08:00:00Z', payment_method: 'Visa **** 4242' },
        { id: '2', invoice_number: 'INV-2026-0019', amount: 99.00, currency: 'USD', status: 'paid', created_at: '2026-06-22T08:00:00Z', payment_method: 'Visa **** 4242' },
        { id: '3', invoice_number: 'INV-2026-0004', amount: 99.00, currency: 'USD', status: 'paid', created_at: '2026-05-22T08:00:00Z', payment_method: 'Visa **** 4242' }
    ]);

    const [allocatedSeats, setAllocatedSeats] = useState<string[]>([
        'michael.finance@alphaforge.ai',
        'sarah.quant@alphaforge.ai',
        'david.risk@alphaforge.ai'
    ]);

    const [newSeatEmail, setNewSeatEmail] = useState('');
    const [activeInterval, setActiveInterval] = useState<'monthly' | 'annual'>('monthly');
    const [loading, setLoading] = useState(false);
    const [couponCode, setCouponCode] = useState('');
    const [couponStatus, setCouponStatus] = useState<string | null>(null);

    const handleAddSeat = (e: React.FormEvent) => {
        e.preventDefault();
        if (!newSeatEmail.includes('@')) return;
        if (allocatedSeats.length >= snapshot.seat_allocation) {
            alert('Maximum seat limit reached. Please upgrade your active plan license.');
            return;
        }
        setAllocatedSeats([...allocatedSeats, newSeatEmail]);
        setNewSeatEmail('');
    };

    const handleRemoveSeat = (emailToRemove: string) => {
        setAllocatedSeats(allocatedSeats.filter(email => email !== emailToRemove));
    };

    const handleUpgradePlan = (planCode: string) => {
        setLoading(true);
        setTimeout(() => {
            setSnapshot(prev => ({
                ...prev,
                active_plan: planCode,
                enabled_features: plans.find(p => p.code === planCode)?.features || prev.enabled_features,
                usage_quotas: plans.find(p => p.code === planCode)?.quotas || prev.usage_quotas
            }));
            setLoading(false);
            alert(`Successfully transformed active plan subscription to: ${planCode.toUpperCase()}`);
        }, 1000);
    };

    const handleApplyCoupon = (e: React.FormEvent) => {
        e.preventDefault();
        if (couponCode.toUpperCase() === 'FORGE25') {
            setCouponStatus('25% OFF promotional discount applied to next billing invoice.');
        } else {
            setCouponStatus('Invalid referral or promotional campaign code.');
        }
    };

    // Safe percentage helper
    const getUsagePercentage = (current: number, max: number) => {
        if (!max || max === 0) return 0;
        return Math.min(Math.round((current / max) * 100), 100);
    };

    return (
        <div className="min-h-screen text-slate-100 p-6 space-y-6" style={{ background: 'linear-gradient(135deg, #090d16 0%, #030408 100%)' }}>

            {/* Header Banner */}
            <div className="flex flex-col md:flex-row md:items-center justify-between p-6 rounded-2xl border border-slate-800 bg-slate-900/40 backdrop-blur-md">
                <div>
                    <h1 className="text-3xl font-extrabold tracking-tight bg-gradient-to-r from-emerald-400 to-teal-300 bg-clip-text text-transparent">
                        Billing & Commercial Dashboard
                    </h1>
                    <p className="text-slate-400 text-sm mt-1">
                        Manage subscription plans, check entitlement Snapshot quotas, allocate licenses, and review invoicing.
                    </p>
                </div>
                <div className="mt-4 md:mt-0 flex items-center space-x-3 bg-emerald-500/10 border border-emerald-500/20 px-4 py-2 rounded-xl">
                    <CheckCircle className="text-emerald-400 h-5 w-5" />
                    <div>
                        <div className="text-xs text-slate-400 uppercase font-semibold">Active Plan status</div>
                        <div className="text-sm font-bold text-slate-200 capitalize">
                            {snapshot.active_plan} ({snapshot.billing_status})
                        </div>
                    </div>
                </div>
            </div>

            {/* Grid: Subscription Center & Live Usage Progress */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

                {/* Left pane: Subscription info */}
                <div className="lg:col-span-1 border border-slate-800/80 bg-slate-950/60 rounded-2xl p-6 space-y-6">
                    <h2 className="text-xl font-bold flex items-center gap-2">
                        <CreditCard className="text-teal-400" />
                        Subscription Center
                    </h2>

                    <div className="space-y-4 rounded-xl bg-slate-900/60 p-4 border border-slate-900">
                        <div className="flex justify-between items-center text-sm">
                            <span className="text-slate-400">License Model</span>
                            <span className="font-semibold text-slate-200 capitalize">{snapshot.license_type.replace('_', ' ')}</span>
                        </div>
                        <div className="flex justify-between items-center text-sm">
                            <span className="text-slate-400">Payment Status</span>
                            <span className="font-bold text-emerald-400 capitalize">{snapshot.last_payment_status}</span>
                        </div>
                        <div className="flex justify-between items-center text-sm">
                            <span className="text-slate-400">Trial Period Status</span>
                            <span className="font-semibold text-slate-200 capitalize">{snapshot.trial_status.replace('_', ' ')}</span>
                        </div>
                        <div className="flex justify-between items-center text-sm">
                            <span className="text-slate-400">Renewal Date</span>
                            <span className="font-semibold text-slate-200">
                                {snapshot.expiration_date ? new Date(snapshot.expiration_date).toLocaleDateString() : 'N/A'}
                            </span>
                        </div>
                    </div>

                    {/* Action button */}
                    <button
                        className="w-full flex items-center justify-center gap-2 bg-gradient-to-r from-teal-500 to-emerald-600 hover:from-teal-400 hover:to-emerald-500 text-slate-950 font-bold py-3 px-4 rounded-xl transition duration-300 shadow-lg"
                        onClick={() => alert('Redirecting to secure Stripe Checkout Customer Portal...')}
                    >
                        Update Payment Card details
                    </button>

                    {/* Dynamic Campaign Coupon check code */}
                    <form onSubmit={handleApplyCoupon} className="space-y-3 pt-2">
                        <label className="text-xs font-semibold text-slate-400 uppercase tracking-wider block">
                            Redeem Promotion Code / Coupon
                        </label>
                        <div className="flex gap-2">
                            <input
                                type="text"
                                placeholder="e.g. FORGE25"
                                value={couponCode}
                                onChange={(e) => setCouponCode(e.target.value)}
                                className="flex-1 bg-slate-900 border border-slate-800 rounded-xl px-3 py-2 text-sm text-slate-200 focus:outline-none focus:border-teal-500"
                            />
                            <button
                                type="submit"
                                className="bg-slate-800 hover:bg-slate-700 text-slate-200 font-semibold px-4 py-2 rounded-xl text-sm border border-slate-700 transition"
                            >
                                Apply
                            </button>
                        </div>
                        {couponStatus && (
                            <p className={`text-xs ${couponStatus.includes('applied') ? 'text-emerald-400' : 'text-rose-400'}`}>
                                {couponStatus}
                            </p>
                        )}
                    </form>
                </div>

                {/* Right pane: Usage gauges */}
                <div className="lg:col-span-2 border border-slate-800/80 bg-slate-950/60 rounded-2xl p-6 space-y-6">
                    <div className="flex justify-between items-center">
                        <h2 className="text-xl font-bold flex items-center gap-2">
                            <Activity className="text-teal-400 animate-pulse" />
                            Real-time Incremental Usage Meters
                        </h2>
                        <span className="text-xs font-semibold px-3 py-1 bg-slate-800 border border-slate-700 text-slate-300 rounded-full">
                            Quota Period resets monthly
                        </span>
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">

                        {/* API Calls Meter */}
                        <div className="border border-slate-900 bg-slate-900/30 rounded-xl p-4 space-y-3">
                            <div className="flex justify-between items-center text-sm">
                                <span className="flex items-center gap-2 text-slate-300">
                                    <Database className="h-4 w-4 text-emerald-400" />
                                    API Queries
                                </span>
                                <span className="font-bold text-slate-100">
                                    {snapshot.current_usage.api_calls?.toLocaleString()} / {snapshot.usage_quotas.api_calls_limit?.toLocaleString() || '∞'}
                                </span>
                            </div>
                            <div className="w-full bg-slate-800 h-2 rounded-full overflow-hidden">
                                <div
                                    className="bg-gradient-to-r from-emerald-500 to-teal-400 h-full rounded-full transition-all duration-500"
                                    style={{ width: `${getUsagePercentage(snapshot.current_usage.api_calls || 0, snapshot.usage_quotas.api_calls_limit || 1)}%` }}
                                />
                            </div>
                            <p className="text-xs text-slate-500">
                                {getUsagePercentage(snapshot.current_usage.api_calls || 0, snapshot.usage_quotas.api_calls_limit || 1)}% of your monthly developer query limit has been consumed.
                            </p>
                        </div>

                        {/* AI Requests Meter */}
                        <div className="border border-slate-900 bg-slate-900/30 rounded-xl p-4 space-y-3">
                            <div className="flex justify-between items-center text-sm">
                                <span className="flex items-center gap-2 text-slate-300">
                                    <Cpu className="h-4 w-4 text-amber-400" />
                                    AI Request Computes
                                </span>
                                <span className="font-bold text-slate-100">
                                    {snapshot.current_usage.ai_requests} / {snapshot.usage_quotas.ai_requests_limit}
                                </span>
                            </div>
                            <div className="w-full bg-slate-800 h-2 rounded-full overflow-hidden">
                                <div
                                    className="bg-gradient-to-r from-amber-500 to-orange-400 h-full rounded-full transition-all duration-500"
                                    style={{ width: `${getUsagePercentage(snapshot.current_usage.ai_requests || 0, snapshot.usage_quotas.ai_requests_limit || 1)}%` }}
                                />
                            </div>
                            <p className="text-xs text-slate-500">
                                {getUsagePercentage(snapshot.current_usage.ai_requests || 0, snapshot.usage_quotas.ai_requests_limit || 1)}% of AI Sandbox request tokens are spent.
                            </p>
                        </div>

                        {/* Storage Meter */}
                        <div className="border border-slate-900 bg-slate-900/30 rounded-xl p-4 space-y-3">
                            <div className="flex justify-between items-center text-sm">
                                <span className="flex items-center gap-2 text-slate-300">
                                    <Layers className="h-4 w-4 text-sky-400" />
                                    Workspace Storage Limit
                                </span>
                                <span className="font-bold text-slate-100">
                                    {snapshot.current_usage.storage_limit_gb} GB / {snapshot.usage_quotas.storage_limit_gb} GB
                                </span>
                            </div>
                            <div className="w-full bg-slate-800 h-2 rounded-full overflow-hidden">
                                <div
                                    className="bg-gradient-to-r from-sky-500 to-indigo-400 h-full rounded-full transition-all duration-500"
                                    style={{ width: `${getUsagePercentage(snapshot.current_usage.storage_limit_gb || 0, snapshot.usage_quotas.storage_limit_gb || 1)}%` }}
                                />
                            </div>
                            <p className="text-xs text-slate-500">
                                {getUsagePercentage(snapshot.current_usage.storage_limit_gb || 0, snapshot.usage_quotas.storage_limit_gb || 1)}% of your cloud volume storage limits utilized.
                            </p>
                        </div>

                        {/* Backtest execution meter */}
                        <div className="border border-slate-900 bg-slate-900/30 rounded-xl p-4 space-y-3">
                            <div className="flex justify-between items-center text-sm">
                                <span className="flex items-center gap-2 text-slate-300">
                                    <Play className="h-4 w-4 text-purple-400" />
                                    Workflow Runs & Backtests
                                </span>
                                <span className="font-bold text-slate-100">
                                    {snapshot.current_usage.workflows} / {snapshot.usage_quotas.workflows_limit}
                                </span>
                            </div>
                            <div className="w-full bg-slate-800 h-2 rounded-full overflow-hidden">
                                <div
                                    className="bg-gradient-to-r from-purple-500 to-indigo-500 h-full rounded-full transition-all duration-500"
                                    style={{ width: `${getUsagePercentage(snapshot.current_usage.workflows || 0, snapshot.usage_quotas.workflows_limit || 1)}%` }}
                                />
                            </div>
                            <p className="text-xs text-slate-500">
                                {getUsagePercentage(snapshot.current_usage.workflows || 0, snapshot.usage_quotas.workflows_limit || 1)}% of distributed strategy test resources spent.
                            </p>
                        </div>

                    </div>
                </div>
            </div>

            {/* Plan comparisons grid */}
            <div className="border border-slate-800/80 bg-slate-950/60 rounded-2xl p-6 space-y-6">
                <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
                    <div>
                        <h2 className="text-xl font-bold flex items-center gap-2">
                            <TrendingUp className="text-teal-400" />
                            Compare & Select Platform Tiers
                        </h2>
                        <p className="text-xs text-slate-400 mt-1">
                            Elevate your limits, access advanced ML tools, run parallel strategy workflows, and expand seat licenses dynamically.
                        </p>
                    </div>

                    <div className="flex rounded-xl bg-slate-900 p-1 border border-slate-800 self-start">
                        <button
                            className={`px-4 py-1.5 rounded-lg text-xs font-bold transition ${activeInterval === 'monthly' ? 'bg-teal-500 text-slate-950' : 'text-slate-400 hover:text-slate-200'}`}
                            onClick={() => setActiveInterval('monthly')}
                        >
                            Monthly Billing
                        </button>
                        <button
                            className={`px-4 py-1.5 rounded-lg text-xs font-bold transition flex items-center gap-1.5 ${activeInterval === 'annual' ? 'bg-teal-500 text-slate-950' : 'text-slate-400 hover:text-slate-200'}`}
                            onClick={() => setActiveInterval('annual')}
                        >
                            Annual Billing
                            <span className="text-[9px] bg-slate-900 font-extrabold text-emerald-400 px-1.5 py-0.5 rounded-md border border-slate-800">
                                Save 15%
                            </span>
                        </button>
                    </div>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                    {plans.map((p) => {
                        const isCurrent = snapshot.active_plan === p.code;
                        const price = activeInterval === 'monthly' ? p.pricing.monthly : p.pricing.annual;

                        return (
                            <div
                                key={p.id}
                                className={`relative rounded-2xl flex flex-col justify-between p-5 border min-h-[380px] transition duration-300 ${isCurrent
                                        ? 'bg-gradient-to-b from-teal-950/20 to-slate-950/50 border-teal-500 shadow-[0_0_15px_rgba(20,184,166,0.15)] shadow-teal-500/10'
                                        : 'bg-slate-900/30 hover:bg-slate-900/55 border-slate-850 hover:border-slate-800'
                                    }`}
                            >
                                {isCurrent && (
                                    <span className="absolute -top-3 left-4 bg-teal-500 text-slate-950 text-[10px] font-extrabold px-3 py-1 rounded-full uppercase tracking-wider">
                                        Current active tier
                                    </span>
                                )}

                                <div>
                                    <h3 className="text-lg font-bold text-slate-200 mt-2">{p.name}</h3>
                                    <div className="mt-4 flex items-baseline">
                                        <span className="text-3xl font-extrabold text-slate-100">${price}</span>
                                        <span className="text-slate-500 text-xs ml-2">/ {activeInterval}</span>
                                    </div>

                                    {/* Quotas overview */}
                                    <div className="mt-5 space-y-2 border-t border-slate-900 pt-4">
                                        <div className="flex justify-between text-xs text-slate-400">
                                            <span>API Queries</span>
                                            <span className="font-bold text-slate-300">{p.quotas.api_calls_limit >= 1000000 ? '1M+' : p.quotas.api_calls_limit?.toLocaleString()}</span>
                                        </div>
                                        <div className="flex justify-between text-xs text-slate-400">
                                            <span>Storage Capacity</span>
                                            <span className="font-bold text-slate-300">{p.quotas.storage_limit_gb} GB</span>
                                        </div>
                                        <div className="flex justify-between text-xs text-slate-400">
                                            <span>AI Sandbox Requests</span>
                                            <span className="font-bold text-slate-300">{p.quotas.ai_requests_limit}</span>
                                        </div>
                                    </div>

                                    {/* Feature lists */}
                                    <div className="mt-5 space-y-2.5">
                                        <div className="text-[10px] font-semibold text-slate-500 uppercase tracking-widest block">Included Entitlements</div>
                                        {p.features.map((f, idx) => (
                                            <div key={idx} className="flex items-center gap-2 text-xs text-slate-350">
                                                <Check className="h-3 w-3 text-teal-400 shrink-0" />
                                                <span className="capitalize">{f.replace('_', ' ')}</span>
                                            </div>
                                        ))}
                                    </div>
                                </div>

                                <div className="mt-6">
                                    {isCurrent ? (
                                        <button
                                            disabled
                                            className="w-full bg-slate-800 text-slate-400 cursor-not-allowed font-bold py-2.5 px-4 rounded-xl text-sm border border-slate-700"
                                        >
                                            Active Plan
                                        </button>
                                    ) : (
                                        <button
                                            disabled={loading}
                                            onClick={() => handleUpgradePlan(p.code)}
                                            className="w-full bg-slate-900 border border-slate-700 hover:bg-slate-850 hover:border-teal-500 text-slate-200 hover:text-teal-400 font-bold py-2.5 px-4 rounded-xl text-sm transition"
                                        >
                                            {loading ? 'Processing...' : `Upgrade to ${p.name.split(' ')[0]}`}
                                        </button>
                                    )}
                                </div>
                            </div>
                        );
                    })}
                </div>
            </div>

            {/* Seat Allocator & License Manager */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">

                {/* Left pane: Seat management */}
                <div className="border border-slate-800/80 bg-slate-950/60 rounded-2xl p-6 space-y-6">
                    <div>
                        <h2 className="text-xl font-bold flex items-center gap-2">
                            <Users className="text-teal-400" />
                            Seat Allocation & Team license Manager
                        </h2>
                        <p className="text-xs text-slate-400 mt-1">
                            Add or remove researchers to allocate concurrent license limits.
                        </p>
                    </div>

                    <form onSubmit={handleAddSeat} className="flex gap-2">
                        <input
                            type="email"
                            placeholder="e.g. trader@alphaforge.ai"
                            value={newSeatEmail}
                            onChange={(e) => setNewSeatEmail(e.target.value)}
                            className="flex-1 bg-slate-900 border border-slate-800 rounded-xl px-3 py-2.5 text-sm text-slate-200 focus:outline-none focus:border-teal-500"
                        />
                        <button
                            type="submit"
                            className="bg-teal-500 hover:bg-teal-400 text-slate-950 font-bold px-4 py-2.5 rounded-xl text-sm transition"
                        >
                            Add email
                        </button>
                    </form>

                    <div className="space-y-2.5 max-h-[220px] overflow-y-auto pr-1">
                        <div className="flex justify-between text-xs text-slate-400 border-b border-slate-900 pb-2">
                            <span>Allocated User</span>
                            <span>Capacity: {allocatedSeats.length} / {snapshot.seat_allocation} Seats</span>
                        </div>

                        {allocatedSeats.map((email, index) => (
                            <div key={index} className="flex justify-between items-center bg-slate-900/40 border border-slate-900/60 px-3 py-2 rounded-xl text-sm">
                                <span className="text-slate-300 font-medium">{email}</span>
                                <button
                                    onClick={() => handleRemoveSeat(email)}
                                    className="text-xs text-rose-400 hover:text-rose-300 font-semibold transition"
                                >
                                    Revoke Seat
                                </button>
                            </div>
                        ))}
                    </div>
                </div>

                {/* Right pane: Invoice center */}
                <div className="border border-slate-800/80 bg-slate-950/60 rounded-2xl p-6 space-y-6">
                    <h2 className="text-xl font-bold flex items-center gap-2">
                        <FileText className="text-teal-400" />
                        Invoicing Center & Receipts
                    </h2>

                    <div className="overflow-x-auto">
                        <table className="w-full text-left border-collapse">
                            <thead>
                                <tr className="border-b border-slate-900 text-slate-450 text-xs uppercase font-semibold">
                                    <th className="py-2.5 px-3">Invoice Number</th>
                                    <th className="py-2.5 px-3">Amount</th>
                                    <th className="py-2.5 px-3">Date</th>
                                    <th className="py-2.5 px-3">Status</th>
                                    <th className="py-2.5 px-3">Actions</th>
                                </tr>
                            </thead>
                            <tbody className="divide-y divide-slate-900 text-sm">
                                {invoices.map((inv) => (
                                    <tr key={inv.id} className="hover:bg-slate-900/30 transition">
                                        <td className="py-3 px-3 font-semibold text-slate-200">{inv.invoice_number}</td>
                                        <td className="py-3 px-3 font-medium text-slate-300">${inv.amount.toFixed(2)}</td>
                                        <td className="py-3 px-3 text-slate-400">{new Date(inv.created_at).toLocaleDateString()}</td>
                                        <td className="py-3 px-3">
                                            <span className="inline-flex items-center gap-1 text-xs font-bold text-emerald-400 bg-emerald-400/5 px-2 py-0.5 rounded-md border border-emerald-900/30">
                                                {inv.status}
                                            </span>
                                        </td>
                                        <td className="py-3 px-3">
                                            <button
                                                onClick={() => alert(`Downloading PDF receipt for invoice: ${inv.invoice_number}`)}
                                                className="text-xs font-semibold text-teal-400 hover:text-teal-300 transition"
                                            >
                                                Download PDF
                                            </button>
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                </div>

            </div>

        </div>
    );
}
