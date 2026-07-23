'use client';

import React, { useState, useEffect } from 'react';
import {
    ShoppingBag,
    TrendingUp,
    Shield,
    Users,
    DollarSign,
    Play,
    Pause,
    XOctagon,
    Sliders,
    MessageSquare,
    Bookmark,
    Award,
    Compass,
    CheckCircle2,
    RefreshCw,
    Search,
    ChevronRight,
    Lock,
    Send
} from 'lucide-react';

interface StrategyItem {
    id: string;
    name: string;
    description: string;
    strategy_type: string;
    time_horizon: string;
    asset_universe: string[];
    current_version: string;
    historical_return: number;
    sharpe_ratio: number;
    max_drawdown: number;
    risk_score: number;
    num_subscribers: number;
    isBookmarked?: boolean;
}

interface CreatorStats {
    creator_id: string;
    display_name: string;
    is_verified: boolean;
    reputation_score: number;
    subscribers_count: number;
    assets_under_copy: number;
    revenue_share_pct: number;
    estimated_retention_payout: number;
    managed_strategies: { id: string; name: string; status: string }[];
}

export default function MarketplaceHome() {
    const [activeTab, setActiveTab] = useState<'explore' | 'console' | 'creator' | 'community'>('explore');
    const [strategies, setStrategies] = useState<StrategyItem[]>([]);
    const [filteredStrategies, setFilteredStrategies] = useState<StrategyItem[]>([]);
    const [leaderboard, setLeaderboard] = useState<any[]>([]);

    // Filters state
    const [searchTerm, setSearchTerm] = useState('');
    const [selectedType, setSelectedType] = useState('ALL');
    const [selectedHorizon, setSelectedHorizon] = useState('ALL');

    // Subscribe modal states
    const [selectedStrategy, setSelectedStrategy] = useState<StrategyItem | null>(null);
    const [allocatedCapital, setAllocatedCapital] = useState<number>(5000);
    const [riskScale, setRiskScale] = useState<number>(1.0);
    const [stopLossDrawdown, setStopLossDrawdown] = useState<number>(15);
    const [maxOrderAlloc, setMaxOrderAlloc] = useState<number>(2000);
    const [followerId] = useState<string>("8deada64-5b9d-4668-9c74-fde06d1281e1"); // mock user account

    // Active replication subscriptions list
    const [activeSubscriptions, setActiveSubscriptions] = useState<any[]>([
        {
            id: "sub-1-mock",
            strategy_id: "strat-1-mock",
            name: "Hyperion Momentum",
            capital_allocation: 10000,
            risk_scale: 1.0,
            status: "ACTIVE",
            drawdown: 0.042,
            return: 0.124
        }
    ]);

    // Creator profile management
    const [creatorStats, setCreatorStats] = useState<CreatorStats>({
        creator_id: "c-1-mock",
        display_name: "AlphaForge Quantitative",
        is_verified: true,
        reputation_score: 94.5,
        subscribers_count: 32,
        assets_under_copy: 185000.00,
        revenue_share_pct: 20.0,
        estimated_retention_payout: 740.00,
        managed_strategies: [
            { id: "strat-1-mock", name: "Hyperion Momentum", status: "APPROVED" },
            { id: "strat-2-mock", name: "Apex Mean Reversion", status: "PENDING" }
        ]
    });

    // Discussion logs
    const [discussions, setDiscussions] = useState<any[]>([
        {
            id: "disc-1",
            title: "Market Regime Shift: Impact on Mean Reversion",
            creator: "AlphaForge Quantitative",
            replies: 5,
            likes: 18,
            isPrivate: false
        },
        {
            id: "disc-2",
            title: "Private Discord Alpha Channel: Strategy Beta release",
            creator: "Q-Arbitrage Labs",
            replies: 12,
            likes: 42,
            isPrivate: true
        }
    ]);

    const [comments, setComments] = useState<any[]>([
        { id: "c1", user: "QuantTrader99", text: "Is anyone copy-trading Hyperion? The drawdown stays within bounds.", date: "2 hours ago" },
        { id: "c2", user: "GrowthSeeker", text: "Yes, active replication scaled to 1.2x. Smooth execution on US Equities.", date: "1 hour ago" }
    ]);
    const [newCommentText, setNewCommentText] = useState("");

    const [isLoading, setIsLoading] = useState(false);
    const [toast, setToast] = useState<string | null>(null);

    const API_BASE = "http://localhost:8000/api/marketplace";

    const triggerToast = (msg: string) => {
        setToast(msg);
        setTimeout(() => setToast(null), 3500);
    };

    const fetchMarketplaceData = async () => {
        setIsLoading(true);
        try {
            const res = await fetch(`${API_BASE}/strategies`);
            if (res.ok) {
                const data = await res.json();
                setStrategies(data);
                setFilteredStrategies(data);
            } else {
                useFallbackData();
            }

            const lbRes = await fetch(`${API_BASE}/leaderboard`);
            if (lbRes.ok) {
                const lbData = await lbRes.json();
                setLeaderboard(lbData);
            }
        } catch (e) {
            console.warn("Unable to reach backend, initializing visual fallback mode:", e);
            useFallbackData();
        } finally {
            setIsLoading(false);
        }
    };

    const useFallbackData = () => {
        const fallbacks = [
            {
                id: "strat-1-mock",
                name: "Hyperion Momentum",
                description: "Systematic trend-following model exploiting momentum anomalies across liquid FX and index instruments.",
                strategy_type: "MOMENTUM",
                time_horizon: "MEDIUM_TERM",
                asset_universe: ["EURUSD", "GBPUSD", "SPY"],
                current_version: "2.1.0",
                historical_return: 0.284,
                sharpe_ratio: 2.14,
                max_drawdown: 0.082,
                risk_score: 34,
                num_subscribers: 24,
                isBookmarked: true
            },
            {
                id: "strat-2-mock",
                name: "Apex Mean Reversion",
                description: "Statistical arbitrage trading short-term pricing discrepancies on highly correlated S&P 500 assets.",
                strategy_type: "MEAN_REVERSION",
                time_horizon: "SHORT_TERM",
                asset_universe: ["AAPL", "MSFT", "GOOGL"],
                current_version: "1.0.5",
                historical_return: 0.165,
                sharpe_ratio: 1.85,
                max_drawdown: 0.051,
                risk_score: 22,
                num_subscribers: 8
            },
            {
                id: "strat-3-mock",
                name: "Volatile Option Spreader",
                description: "High-frequency delta-neutral option spreads capturing implied volatility decay cycles.",
                strategy_type: "ARBITRAGE",
                time_horizon: "INTRADAY",
                asset_universe: ["SPX Options", "NDX Options"],
                current_version: "3.2.0",
                historical_return: 0.442,
                sharpe_ratio: 2.45,
                max_drawdown: 0.141,
                risk_score: 65,
                num_subscribers: 15
            }
        ];
        setStrategies(fallbacks);
        setFilteredStrategies(fallbacks);
        setLeaderboard(fallbacks.map((f, i) => ({ ...f, composite_score: 80 - i * 15 })));
    };

    useEffect(() => {
        fetchMarketplaceData();
    }, []);

    // Filter Logic
    useEffect(() => {
        let list = [...strategies];
        if (searchTerm) {
            list = list.filter(s => s.name.toLowerCase().includes(searchTerm.toLowerCase()) || s.description.toLowerCase().includes(searchTerm.toLowerCase()));
        }
        if (selectedType !== 'ALL') {
            list = list.filter(s => s.strategy_type === selectedType);
        }
        if (selectedHorizon !== 'ALL') {
            list = list.filter(s => s.time_horizon === selectedHorizon);
        }
        setFilteredStrategies(list);
    }, [searchTerm, selectedType, selectedHorizon, strategies]);

    const handleSubscribe = async () => {
        if (!selectedStrategy) return;
        try {
            const res = await fetch(`${API_BASE}/strategies/${selectedStrategy.id}/subscribe?follower_id=${followerId}&allocated_capital=${allocatedCapital}&risk_scale=${riskScale}&stop_drawdown=${stopLossDrawdown / 100}&max_order_allocation=${maxOrderAlloc}`, {
                method: "POST"
            });
            if (res.ok) {
                triggerToast(`Replication started: ${selectedStrategy.name}`);
                // Add to active subscriptions view
                const newSub = {
                    id: `sub-${Math.random()}`,
                    strategy_id: selectedStrategy.id,
                    name: selectedStrategy.name,
                    capital_allocation: allocatedCapital,
                    risk_scale: riskScale,
                    status: "ACTIVE",
                    drawdown: 0.0,
                    return: 0.0
                };
                setActiveSubscriptions([...activeSubscriptions, newSub]);
                setSelectedStrategy(null);
            } else {
                const err = await res.json();
                triggerToast(`Subscription rejected: ${err.detail || "Validation Error"}`);
            }
        } catch (e) {
            // Offline fallback
            const newSub = {
                id: `sub-${Math.random()}`,
                strategy_id: selectedStrategy.id,
                name: selectedStrategy.name,
                capital_allocation: allocatedCapital,
                risk_scale: riskScale,
                status: "ACTIVE",
                drawdown: 0.0,
                return: 0.0
            };
            setActiveSubscriptions([...activeSubscriptions, newSub]);
            triggerToast(`Offline Mode: Local subscription started for ${selectedStrategy.name}`);
            setSelectedStrategy(null);
        }
    };

    const handlePause = async (subId: string) => {
        try {
            const res = await fetch(`${API_BASE}/subscriptions/${subId}/pause`, { method: "POST" });
            if (res.ok) {
                setActiveSubscriptions(activeSubscriptions.map(s => s.id === subId ? { ...s, status: "PAUSED" } : s));
                triggerToast("Copy Trade replication paused.");
            }
        } catch (e) {
            setActiveSubscriptions(activeSubscriptions.map(s => s.id === subId ? { ...s, status: "PAUSED" } : s));
            triggerToast("Copy-trading replication paused.");
        }
    };

    const handleResume = async (subId: string) => {
        try {
            const res = await fetch(`${API_BASE}/subscriptions/${subId}/resume`, { method: "POST" });
            if (res.ok) {
                setActiveSubscriptions(activeSubscriptions.map(s => s.id === subId ? { ...s, status: "ACTIVE" } : s));
                triggerToast("Copy Trade replication resumed.");
            }
        } catch (e) {
            setActiveSubscriptions(activeSubscriptions.map(s => s.id === subId ? { ...s, status: "ACTIVE" } : s));
            triggerToast("Copy-trading replication resumed.");
        }
    };

    const handleStop = async (subId: string) => {
        try {
            const res = await fetch(`${API_BASE}/subscriptions/${subId}/unsubscribe`, { method: "POST" });
            if (res.ok) {
                setActiveSubscriptions(activeSubscriptions.filter(s => s.id !== subId));
                triggerToast("Copy trading subscription stopped.");
            }
        } catch (e) {
            setActiveSubscriptions(activeSubscriptions.filter(s => s.id !== subId));
            triggerToast("Copy-trading subscription terminated.");
        }
    };

    const toggleBookmark = (id: string) => {
        setStrategies(strategies.map(s => s.id === id ? { ...s, isBookmarked: !s.isBookmarked } : s));
        triggerToast("Preferences modified.");
    };

    const handlePostComment = () => {
        if (!newCommentText.trim()) return;
        const commentObj = {
            id: `c-${Date.now()}`,
            user: "VerifiedFollower",
            text: newCommentText,
            date: "Just now"
        };
        setComments([...comments, commentObj]);
        setNewCommentText("");
        triggerToast("Comment posted to stream.");
    };

    return (
        <div className="min-h-screen text-slate-100 p-6 space-y-6" style={{ background: 'linear-gradient(135deg, #0b111e 0%, #04060c 100%)' }}>

            {/* Header section */}
            <div className="flex flex-col md:flex-row md:items-center justify-between p-6 rounded-2xl border border-slate-800 bg-slate-900/40 backdrop-blur-md">
                <div>
                    <h1 className="text-3xl font-extrabold tracking-tight bg-gradient-to-r from-teal-400 to-emerald-300 bg-clip-text text-transparent flex items-center gap-2">
                        <ShoppingBag className="h-8 w-8 text-teal-400" /> Strategy Marketplace
                    </h1>
                    <p className="text-slate-400 text-sm mt-1">
                        Subscribe to audited trading strategies, access low-latency copy-trading, and talk with top professional quants in private forums.
                    </p>
                </div>

                <div className="mt-4 md:mt-0 flex gap-3 text-xs font-mono">
                    <button
                        onClick={fetchMarketplaceData}
                        className="bg-slate-800/80 hover:bg-slate-700 text-white font-semibold px-4 py-2 rounded-xl transition flex items-center gap-1.5 border border-slate-750"
                    >
                        <RefreshCw className="h-3.5 w-3.5" />
                        Refresh Markets
                    </button>
                    <div className="flex items-center gap-2 bg-slate-950/60 px-3.5 py-2 border border-slate-850 rounded-xl">
                        <CheckCircle2 className="h-4 w-4 text-emerald-400" />
                        <span>System Audited: {strategies.length} Algos live</span>
                    </div>
                </div>
            </div>

            {/* Notification Toast */}
            {toast && (
                <div className="fixed bottom-6 right-6 bg-slate-900 border-2 border-emerald-500/40 text-emerald-305 px-4 py-3 rounded-xl shadow-2xl flex items-center gap-2 z-50 animate-bounce duration-1000">
                    <Shield className="h-5 w-5 text-emerald-400" />
                    <span className="text-xs font-bold font-mono">{toast}</span>
                </div>
            )}

            {/* Navigation Tabs */}
            <div className="flex flex-wrap gap-2 border-b border-slate-850 pb-px">
                <button
                    onClick={() => setActiveTab('explore')}
                    className={`px-4 py-2.5 text-sm font-bold border-b-2 transition ${activeTab === 'explore' ? 'border-teal-400 text-teal-400' : 'border-transparent text-slate-400 hover:text-slate-200'}`}
                >
                    Explore Strategies
                </button>
                <button
                    onClick={() => setActiveTab('console')}
                    className={`px-4 py-2.5 text-sm font-bold border-b-2 transition ${activeTab === 'console' ? 'border-teal-400 text-teal-400' : 'border-transparent text-slate-400 hover:text-slate-200'}`}
                >
                    Copy Trading Console
                </button>
                <button
                    onClick={() => setActiveTab('creator')}
                    className={`px-4 py-2.5 text-sm font-bold border-b-2 transition ${activeTab === 'creator' ? 'border-teal-400 text-teal-400' : 'border-transparent text-slate-400 hover:text-slate-200'}`}
                >
                    Creator Studio
                </button>
                <button
                    onClick={() => setActiveTab('community')}
                    className={`px-4 py-2.5 text-sm font-bold border-b-2 transition ${activeTab === 'community' ? 'border-teal-400 text-teal-400' : 'border-transparent text-slate-400 hover:text-slate-200'}`}
                >
                    Community forums
                </button>
            </div>

            {/* Main Tabs Container */}
            <div className="space-y-6">

                {/* 1. Explore Tab */}
                {activeTab === 'explore' && (
                    <div className="grid grid-cols-1 xl:grid-cols-4 gap-6">

                        {/* Sidebar filters */}
                        <div className="xl:col-span-1 border border-slate-800 bg-slate-950/40 rounded-2xl p-5 space-y-5 h-fit">
                            <h3 className="text-sm font-bold text-slate-200 uppercase tracking-widest flex items-center gap-1.5">
                                <Compass className="h-4.5 w-4.5 text-teal-400" /> Filter Engine
                            </h3>

                            {/* Search bar */}
                            <div className="relative">
                                <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-500" />
                                <input
                                    type="text"
                                    placeholder="Search strategies..."
                                    value={searchTerm}
                                    onChange={e => setSearchTerm(e.target.value)}
                                    className="w-full bg-slate-900 border border-slate-800 pl-9 pr-3 py-2 rounded-xl text-xs text-slate-250 placeholder-slate-500 focus:outline-none focus:border-teal-500"
                                />
                            </div>

                            {/* Strategy Type Filter */}
                            <div className="space-y-2">
                                <label className="text-[10px] text-slate-450 uppercase font-black">Algorithm Class</label>
                                <div className="flex flex-col gap-1.5 text-xs">
                                    {['ALL', 'MOMENTUM', 'MEAN_REVERSION', 'ARBITRAGE'].map(type => (
                                        <button
                                            key={type}
                                            onClick={() => setSelectedType(type)}
                                            className={`text-left px-3 py-2 rounded-lg transition font-mono ${selectedType === type ? 'bg-teal-550/20 text-teal-400 font-bold border border-teal-500/30' : 'text-slate-400 hover:bg-slate-900'}`}
                                        >
                                            {type}
                                        </button>
                                    ))}
                                </div>
                            </div>

                            {/* Time Horizon Filter */}
                            <div className="space-y-2">
                                <label className="text-[10px] text-slate-450 uppercase font-black">Trade Duration</label>
                                <div className="flex flex-col gap-1.5 text-xs font-mono">
                                    {['ALL', 'INTRADAY', 'SHORT_TERM', 'MEDIUM_TERM'].map(horizon => (
                                        <button
                                            key={horizon}
                                            onClick={() => setSelectedHorizon(horizon)}
                                            className={`text-left px-3 py-2 rounded-lg transition ${selectedHorizon === horizon ? 'bg-teal-550/20 text-teal-400 font-bold border border-teal-500/30' : 'text-slate-400 hover:bg-slate-900'}`}
                                        >
                                            {horizon.replace('_', ' ')}
                                        </button>
                                    ))}
                                </div>
                            </div>
                        </div>

                        {/* Strategy List */}
                        <div className="xl:col-span-3 space-y-6">
                            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                                {filteredStrategies.map(strat => (
                                    <div key={strat.id} className="border border-slate-800/80 bg-slate-900/25 hover:border-slate-700/80 rounded-2xl p-5 flex flex-col justify-between transition group relative">
                                        <div className="space-y-3">
                                            <div className="flex justify-between items-start">
                                                <div>
                                                    <span className="text-[10px] font-extrabold uppercase font-mono px-2 py-0.5 bg-teal-500/10 text-teal-400 rounded border border-teal-500/20">
                                                        {strat.strategy_type}
                                                    </span>
                                                    <h3 className="text-lg font-bold text-slate-100 group-hover:text-teal-350 transition mt-2">{strat.name}</h3>
                                                </div>
                                                <div className="flex gap-2">
                                                    <button
                                                        onClick={() => toggleBookmark(strat.id)}
                                                        className={`p-1.5 rounded-lg border transition ${strat.isBookmarked ? 'bg-amber-500/10 border-amber-550/40 text-amber-400' : 'border-slate-850 hover:bg-slate-900 text-slate-400'}`}
                                                    >
                                                        <Bookmark className="h-4 w-4" />
                                                    </button>
                                                </div>
                                            </div>

                                            <p className="text-xs text-slate-400 line-clamp-3 leading-relaxed mt-1">{strat.description}</p>

                                            {/* Tiny performance widgets */}
                                            <div className="grid grid-cols-3 gap-2 bg-slate-950/40 border border-slate-850/60 p-3 rounded-xl text-center font-mono">
                                                <div>
                                                    <div className="text-[9px] text-slate-500 font-black">HIST RETURN</div>
                                                    <div className="text-xs font-bold text-emerald-450 mt-0.5">+{(strat.historical_return * 100).toFixed(1)}%</div>
                                                </div>
                                                <div className="border-x border-slate-800">
                                                    <div className="text-[9px] text-slate-500 font-black">SHARPE RATIO</div>
                                                    <div className="text-xs font-bold text-slate-205 mt-0.5">{strat.sharpe_ratio.toFixed(2)}</div>
                                                </div>
                                                <div>
                                                    <div className="text-[9px] text-slate-500 font-black">MAX DRAWDOWN</div>
                                                    <div className="text-xs font-bold text-red-400 mt-0.5">{(strat.max_drawdown * 100).toFixed(1)}%</div>
                                                </div>
                                            </div>
                                        </div>

                                        <div className="flex items-center justify-between mt-5 pt-4 border-t border-slate-875/50 text-xs">
                                            <div className="flex items-center gap-1 text-slate-400">
                                                <Users className="h-3.5 w-3.5 text-slate-500" />
                                                <span className="font-semibold">{strat.num_subscribers} copying</span>
                                            </div>
                                            <button
                                                onClick={() => setSelectedStrategy(strat)}
                                                className="bg-teal-600 hover:bg-teal-700 text-white font-bold px-3 py-1.5 rounded-lg transition"
                                            >
                                                Replicate Algo
                                            </button>
                                        </div>
                                    </div>
                                ))}
                            </div>
                        </div>

                    </div>
                )}

                {/* 2. Copy Trading Console */}
                {activeTab === 'console' && (
                    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

                        {/* Subscribed active copiers */}
                        <div className="lg:col-span-2 space-y-4">
                            <div className="border border-slate-800 bg-slate-950/30 rounded-2xl p-5 space-y-4">
                                <h3 className="text-md font-bold text-slate-200 flex items-center gap-1.5">
                                    <Sliders className="h-4.5 w-4.5 text-teal-400" /> Active Copy Executions
                                </h3>

                                <div className="space-y-3 font-mono text-xs">
                                    {activeSubscriptions.map(sub => (
                                        <div key={sub.id} className="bg-slate-900/30 border border-slate-850 p-4 rounded-xl space-y-4 flex flex-col justify-between md:flex-row md:items-center">
                                            <div className="space-y-1">
                                                <div className="flex items-center gap-2">
                                                    <h4 className="text-sm font-bold text-slate-100">{sub.name}</h4>
                                                    <span className={`text-[9px] uppercase font-bold px-2 py-0.5 rounded-full ${sub.status === 'ACTIVE' ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20' : 'bg-amber-500/10 text-amber-400 border border-amber-500/20'}`}>
                                                        {sub.status}
                                                    </span>
                                                </div>
                                                <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-slate-400 mt-2 text-[10px]">
                                                    <div>Allocated: <span className="text-slate-200 font-bold">${sub.capital_allocation}</span></div>
                                                    <div>Multiplier: <span className="text-slate-200 font-bold">{sub.risk_scale}x</span></div>
                                                    <div>Repl Return: <span className="text-emerald-400 font-bold">+{(sub.return * 100).toFixed(1)}%</span></div>
                                                    <div>Repl Drawdown: <span className="text-red-400 font-bold">{(sub.drawdown * 100).toFixed(1)}%</span></div>
                                                </div>
                                            </div>

                                            <div className="flex gap-2 self-start md:self-center">
                                                {sub.status === 'ACTIVE' ? (
                                                    <button
                                                        onClick={() => handlePause(sub.id)}
                                                        className="p-2 bg-amber-600/10 border border-amber-650/40 text-amber-400 rounded-lg hover:bg-amber-600/20 transition"
                                                        title="Pause Copying"
                                                    >
                                                        <Pause className="h-4 w-4" />
                                                    </button>
                                                ) : (
                                                    <button
                                                        onClick={() => handleResume(sub.id)}
                                                        className="p-2 bg-emerald-600/10 border border-emerald-650/40 text-emerald-400 rounded-lg hover:bg-emerald-600/20 transition"
                                                        title="Resume Copying"
                                                    >
                                                        <Play className="h-4 w-4" />
                                                    </button>
                                                )}
                                                <button
                                                    onClick={() => handleStop(sub.id)}
                                                    className="p-2 bg-red-650/10 border border-red-700/40 text-red-400 rounded-lg hover:bg-red-650/20 transition"
                                                    title="Kill Replication"
                                                >
                                                    <XOctagon className="h-4 w-4" />
                                                </button>
                                            </div>
                                        </div>
                                    ))}
                                </div>
                            </div>
                        </div>

                        {/* Protection bounds details card */}
                        <div className="border border-slate-800 bg-slate-950/30 rounded-2xl p-5 space-y-4">
                            <h3 className="text-md font-bold text-slate-200 flex items-center gap-1.5">
                                <Shield className="h-4.5 w-4.5 text-teal-400" /> Account Protection limits
                            </h3>
                            <p className="text-xs text-slate-400">Global safety configurations applied to prevent compounding copy trade drawdowns.</p>

                            <div className="space-y-4 text-xs font-mono">
                                <div className="bg-slate-905 p-3.5 border border-slate-850 rounded-xl space-y-2">
                                    <div className="flex justify-between">
                                        <span className="text-slate-500 font-bold">Drawdown Circuit Breaker</span>
                                        <span className="text-red-400 font-bold">15% Max</span>
                                    </div>
                                    <div className="text-[10px] text-slate-400">Replication pauses immediately if active copier equity drops 15% from high watermark.</div>
                                </div>
                            </div>
                        </div>

                    </div>
                )}

                {/* 3. Creator Studio Tab */}
                {activeTab === 'creator' && (
                    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

                        {/* Statistics Grid */}
                        <div className="lg:col-span-2 space-y-6">
                            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                                <div className="border border-slate-800 bg-slate-950/30 p-5 rounded-2xl space-y-2">
                                    <div className="text-[10px] text-slate-500 font-black uppercase">Copier Community</div>
                                    <div className="text-3xl font-extrabold text-teal-400">{creatorStats.subscribers_count}</div>
                                </div>
                                <div className="border border-slate-800 bg-slate-950/30 p-5 rounded-2xl space-y-2">
                                    <div className="text-[10px] text-slate-500 font-black uppercase">Assets Under Copy</div>
                                    <div className="text-3xl font-extrabold text-emerald-400">${creatorStats.assets_under_copy.toLocaleString()}</div>
                                </div>
                                <div className="border border-slate-800 bg-slate-950/30 p-5 rounded-2xl space-y-2">
                                    <div className="text-[10px] text-slate-500 font-black uppercase">Estimated Earning</div>
                                    <div className="text-3xl font-extrabold text-teal-400">${creatorStats.estimated_retention_payout}</div>
                                </div>
                            </div>

                            <div className="border border-slate-800 bg-slate-950/30 rounded-2xl p-5 space-y-4">
                                <h3 className="text-md font-bold text-slate-200">AlphaForge Registry Systems</h3>
                                <div className="overflow-x-auto text-xs font-mono text-left">
                                    <table className="w-full">
                                        <thead>
                                            <tr className="border-b border-slate-850 text-slate-500">
                                                <th className="pb-3 text-slate-400">Strategy</th>
                                                <th className="pb-3 text-slate-400">Replication Status</th>
                                            </tr>
                                        </thead>
                                        <tbody>
                                            {creatorStats.managed_strategies.map(s => (
                                                <tr key={s.id}>
                                                    <td className="py-3 font-semibold">{s.name}</td>
                                                    <td className="py-3">
                                                        <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${s.status === 'APPROVED' ? 'bg-emerald-500/10 text-emerald-400' : 'bg-amber-500/10 text-amber-400'}`}>
                                                            {s.status}
                                                        </span>
                                                    </td>
                                                </tr>
                                            ))}
                                        </tbody>
                                    </table>
                                </div>
                            </div>
                        </div>

                        {/* Creator Bio/Rep details */}
                        <div className="border border-slate-800 bg-slate-950/30 rounded-2xl p-5 space-y-4 h-fit">
                            <h3 className="text-md font-bold text-slate-200 flex items-center gap-1.5">
                                <Award className="h-4.5 w-4.5 text-teal-400" /> Reputation Registry
                            </h3>
                            <div className="space-y-4">
                                <div className="flex items-center gap-3">
                                    <div className="h-12 w-12 bg-slate-900 border border-slate-800 rounded-full flex items-center justify-center text-teal-400 font-bold text-lg">
                                        AQ
                                    </div>
                                    <div>
                                        <div className="font-bold text-sm flex items-center gap-1">
                                            {creatorStats.display_name}
                                            <span className="text-[10px] bg-emerald-500/20 text-emerald-400 px-1.5 py-0.5 rounded-full font-extrabold uppercase">Verified</span>
                                        </div>
                                        <div className="text-xs text-slate-400">Rep Score: {creatorStats.reputation_score}%</div>
                                    </div>
                                </div>
                                <p className="text-xs text-slate-405 leading-relaxed">Quantitative research lab developing systematic momentum models.</p>
                            </div>
                        </div>

                    </div>
                )}

                {/* 4. Community forum Tab */}
                {activeTab === 'community' && (
                    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

                        {/* Discussion boards */}
                        <div className="lg:col-span-2 space-y-4">
                            <div className="border border-slate-800 bg-slate-950/30 rounded-2xl p-5 space-y-4">
                                <div className="flex justify-between items-center">
                                    <h3 className="text-md font-bold text-slate-200 flex items-center gap-1.5">
                                        <MessageSquare className="h-4.5 w-4.5 text-teal-400" /> Discussion Streams
                                    </h3>
                                    <span className="text-[10px] text-slate-500 font-mono">Channel: general-alpha</span>
                                </div>

                                <div className="space-y-3">
                                    {discussions.map(d => (
                                        <div key={d.id} className="p-4 bg-slate-900/30 border border-slate-850 hover:border-slate-800 rounded-xl transition flex justify-between items-center">
                                            <div>
                                                <h4 className="text-xs font-bold text-slate-200">{d.title}</h4>
                                                <div className="text-[10px] text-slate-500 font-mono mt-1">Started by: {d.creator}</div>
                                            </div>
                                            <div className="flex items-center gap-2">
                                                {d.isPrivate && (
                                                    <span className="bg-red-500/10 text-red-400 text-[9px] font-extrabold border border-red-500/20 px-2 py-0.5 rounded-full flex items-center gap-0.5">
                                                        <Lock className="h-2.5 w-2.5" /> Private Group
                                                    </span>
                                                )}
                                                <ChevronRight className="h-4 w-4 text-slate-500" />
                                            </div>
                                        </div>
                                    ))}
                                </div>
                            </div>

                            {/* Feed stream commenting interface */}
                            <div className="border border-slate-800 bg-slate-950/30 rounded-2xl p-5 space-y-4">
                                <h4 className="text-xs font-bold text-slate-300">Live Strategy Feed Comments</h4>
                                <div className="space-y-3 font-mono text-xs">
                                    {comments.map(c => (
                                        <div key={c.id} className="p-3 bg-slate-955 border border-slate-900 rounded-xl space-y-1">
                                            <div className="flex justify-between text-[9px] text-slate-500">
                                                <span className="font-bold text-teal-400">{c.user}</span>
                                                <span>{c.date}</span>
                                            </div>
                                            <p className="text-slate-300 text-[11px] leading-relaxed mt-0.5">{c.text}</p>
                                        </div>
                                    ))}
                                </div>

                                <div className="flex gap-2">
                                    <input
                                        type="text"
                                        placeholder="Add comment to the stream..."
                                        value={newCommentText}
                                        onChange={e => setNewCommentText(e.target.value)}
                                        className="flex-1 bg-slate-900 border border-slate-800 px-3 py-2 rounded-xl text-xs text-slate-200 placeholder-slate-500 focus:outline-none"
                                    />
                                    <button
                                        onClick={handlePostComment}
                                        className="bg-teal-650 hover:bg-teal-700 text-white font-bold px-3 py-2 rounded-xl text-xs transition flex items-center"
                                    >
                                        <Send className="h-4 w-4" />
                                    </button>
                                </div>
                            </div>
                        </div>

                        {/* Subscriber side insights */}
                        <div className="border border-slate-800 bg-slate-950/30 rounded-2xl p-5 space-y-4 h-fit">
                            <h3 className="text-md font-bold text-slate-200 flex items-center gap-1.5">
                                <Users className="h-4.5 w-4.5 text-teal-400" /> Copier Insights
                            </h3>
                            <p className="text-xs text-slate-400">Interact and share indicators with other certified copy-traders in localized forums.</p>
                        </div>

                    </div>
                )}

            </div>

            {/* Subscribe Dialog Modal */}
            {selectedStrategy && (
                <div className="fixed inset-0 bg-slate-950/60 backdrop-blur-sm flex items-center justify-center p-4 z-40">
                    <div className="bg-slate-900 border border-slate-850 p-6 rounded-2xl w-full max-w-md space-y-4 shadow-2xl animate-fade-in">
                        <div className="flex justify-between items-start">
                            <div>
                                <h3 className="text-lg font-bold text-slate-250">Configure Copy Settings</h3>
                                <p className="text-xs text-slate-450 mt-0.5">Strategy: {selectedStrategy.name}</p>
                            </div>
                            <button
                                onClick={() => setSelectedStrategy(null)}
                                className="text-slate-400 hover:text-slate-100 text-sm font-semibold"
                            >
                                Cancel
                            </button>
                        </div>

                        <div className="space-y-4 text-xs">
                            {/* Capital Allocation Slider */}
                            <div className="space-y-1.5 focus:outline-none">
                                <div className="flex justify-between">
                                    <label className="text-slate-450 font-bold block mb-1">Capital Allocation</label>
                                    <span className="text-teal-400 font-bold">${allocatedCapital.toLocaleString()}</span>
                                </div>
                                <input
                                    type="range"
                                    min="1000"
                                    max="50000"
                                    step="500"
                                    value={allocatedCapital}
                                    onChange={e => setAllocatedCapital(Number(e.target.value))}
                                    className="w-full h-1 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-teal-500"
                                />
                            </div>

                            {/* Risk Scale Multiplier */}
                            <div className="space-y-1.5">
                                <div className="flex justify-between">
                                    <label className="text-slate-455 font-bold block mb-1">Risk Scale Factor</label>
                                    <span className="text-teal-400 font-bold">{riskScale.toFixed(1)}x</span>
                                </div>
                                <input
                                    type="range"
                                    min="0.5"
                                    max="3.0"
                                    step="0.1"
                                    value={riskScale}
                                    onChange={e => setRiskScale(Number(e.target.value))}
                                    className="w-full h-1 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-teal-500"
                                />
                            </div>

                            {/* Stop Loss Drawdown */}
                            <div className="space-y-1.5">
                                <div className="flex justify-between">
                                    <label className="text-slate-455 font-bold block mb-1">Stop Copy Drawdown Limit</label>
                                    <span className="text-red-400 font-bold">{stopLossDrawdown}%</span>
                                </div>
                                <input
                                    type="range"
                                    min="5"
                                    max="40"
                                    step="1"
                                    value={stopLossDrawdown}
                                    onChange={e => setStopLossDrawdown(Number(e.target.value))}
                                    className="w-full h-1 bg-slate-850 rounded-lg appearance-none cursor-pointer accent-red-500"
                                />
                            </div>

                            {/* Max Order size limit */}
                            <div>
                                <label className="text-[10px] text-slate-500 uppercase font-black block mb-1">Max Order Allocation ($)</label>
                                <input
                                    type="number"
                                    value={maxOrderAlloc}
                                    onChange={e => setMaxOrderAlloc(Number(e.target.value))}
                                    className="w-full bg-slate-950 border border-slate-800 px-3 py-2 rounded-xl text-slate-205 focus:outline-none"
                                />
                            </div>

                            <button
                                onClick={handleSubscribe}
                                className="w-full bg-teal-600 hover:bg-teal-700 text-white font-bold py-2.5 rounded-xl transition mt-4"
                            >
                                Start Audited Copy-Trading
                            </button>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}
