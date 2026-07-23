'use client';

import React, { useState, useEffect } from 'react';
import {
    Globe,
    Compass,
    TrendingUp,
    Filter,
    DollarSign,
    Smile,
    ShieldAlert,
    Menu,
    ListFilter,
    Activity,
    LineChart,
    PieChart,
    BarChart,
    Database,
    Zap,
    Download,
    RefreshCw
} from 'lucide-react';

interface Asset {
    id: string;
    ticker: string;
    name: string;
    asset_class: string;
    primary_exchange: string;
    base_currency: string;
    description: string;
}

export default function GlobalIntelligenceDashboard() {
    const [activeTab, setActiveTab] = useState<'workspace' | 'correlation' | 'altdata' | 'microstructure'>('workspace');
    const [assets, setAssets] = useState<Asset[]>([
        { id: '1', ticker: 'AAPL', name: 'Apple Inc.', asset_class: 'Equities', primary_exchange: 'NASDAQ', base_currency: 'USD', description: 'Consumer tech giant' },
        { id: '2', ticker: 'RELIANCE', name: 'Reliance Industries', asset_class: 'Equities', primary_exchange: 'NSE', base_currency: 'INR', description: 'Conglomerate' },
        { id: '3', ticker: 'BTC', name: 'Bitcoin', asset_class: 'Digital Assets', primary_exchange: 'Binance', base_currency: 'USD', description: 'Decentralized cryptocurrency' },
        { id: '4', ticker: 'US10Y', name: 'US 10-Year Bond', asset_class: 'Bonds', primary_exchange: 'CME', base_currency: 'USD', description: 'Benchmark government bond' },
        { id: '5', ticker: 'GC', name: 'Gold Futures', asset_class: 'Commodities', primary_exchange: 'CME', base_currency: 'USD', description: 'Precious metal benchmark' }
    ]);

    // FX Normalization state
    const [convertAmount, setConvertAmount] = useState<number>(1000);
    const [fromCurr, setFromCurr] = useState<string>('USD');
    const [toCurr, setToCurr] = useState<string>('INR');
    const [convertedVal, setConvertedVal] = useState<number>(83000);

    // Form inputs for new asset register
    const [newTicker, setNewTicker] = useState<string>('');
    const [newName, setNewName] = useState<string>('');
    const [newClass, setNewClass] = useState<string>('Equities');
    const [newExchange, setNewExchange] = useState<string>('NASDAQ');
    const [newCurrency, setNewCurrency] = useState<string>('USD');
    const [newDesc, setNewDesc] = useState<string>('');

    // API loading states
    const [isLoading, setIsLoading] = useState<boolean>(true);
    const [isSeeding, setIsSeeding] = useState<boolean>(false);
    const [errorMsg, setErrorMsg] = useState<string | null>(null);

    // Session status state
    const [sessions, setSessions] = useState<Record<string, string>>({
        "NSE": "OPEN", "BSE": "OPEN", "NYSE": "CLOSED", "NASDAQ": "CLOSED", "LSE": "CLOSED", "CME": "OPEN"
    });

    // Sub-segment data state
    const [correlations, setCorrelations] = useState<Record<string, Record<string, number>>>({
        "AAPL": { "AAPL": 1.0, "RELIANCE": 0.25, "BTC": 0.42, "US10Y": -0.31, "GC": 0.12 },
        "RELIANCE": { "AAPL": 0.25, "RELIANCE": 1.0, "BTC": 0.18, "US10Y": -0.05, "GC": 0.35 },
        "BTC": { "AAPL": 0.42, "RELIANCE": 0.18, "BTC": 1.0, "US10Y": -0.15, "GC": 0.22 },
        "US10Y": { "AAPL": -0.31, "RELIANCE": -0.05, "BTC": -0.15, "US10Y": 1.0, "GC": -0.48 },
        "GC": { "AAPL": 0.12, "RELIANCE": 0.35, "BTC": 0.22, "US10Y": -0.48, "GC": 1.0 }
    });

    const [sectorRotations, setSectorRotations] = useState<Record<string, number>>({
        "Technology": 0.72,
        "Financials": 0.45,
        "Healthcare": -0.12,
        "Energy": 0.88,
        "Utilities": -0.35
    });

    const [alternativeData, setAlternativeData] = useState({
        averageSentiment: 0.38,
        macroRegime: "EXPANSION",
        esg: {
            environmental: 72.5,
            social: 81.0,
            governance: 78.2,
            total: 77.2
        },
        shippingActivityScore: 84.1,
        satelliteRefineryThroughput: "HIGH_INTENSITY"
    });

    const [microstructure, setMicrostructure] = useState<Record<string, any>>({
        "AAPL": { spreadBps: 2.12, imbalance: 0.18, volatilityRegime: "NORMAL" },
        "RELIANCE": { spreadBps: 4.85, imbalance: -0.05, volatilityRegime: "LOW_VOLATILITY" },
        "BTC": { spreadBps: 12.4, imbalance: 0.45, volatilityRegime: "HIGH_VOLATILITY" }
    });

    const [regionalExposures, setRegionalExposures] = useState<Record<string, number>>({
        "Americas": 0.50,
        "Asia": 0.30,
        "Europe": 0.20
    });

    const [currencyExposures, setCurrencyExposures] = useState<Record<string, any>>({
        "total_value_base": 750000.0,
        "currency_distribution_pct": {
            "USD": 0.60,
            "INR": 0.40
        }
    });

    const API_BASE = "http://localhost:8000/api/global-intelligence";

    const fetchAssets = async () => {
        try {
            const res = await fetch(`${API_BASE}/assets`);
            if (res.ok) {
                const data = await res.json();
                if (data && data.length > 0) {
                    setAssets(data);
                }
            }
        } catch (e) {
            console.warn("Failed fetching assets, using fallback state:", e);
        }
    };

    const fetchLatestSnapshot = async () => {
        setIsLoading(true);
        try {
            const res = await fetch(`${API_BASE}/snapshots/latest`);
            if (res.ok) {
                const data = await res.json();

                if (data.session_status) setSessions(data.session_status);
                if (data.cross_asset_correlations) setCorrelations(data.cross_asset_correlations);
                if (data.sector_rotation_scores) setSectorRotations(data.sector_rotation_scores);

                if (data.alternative_data_summary) {
                    const alt = data.alternative_data_summary;
                    setAlternativeData({
                        averageSentiment: alt.average_sentiment ?? 0.38,
                        macroRegime: alt.macro_regime?.macro_regime ?? "EXPANSION",
                        esg: {
                            environmental: alt.esg_details?.environmental ?? 72.5,
                            social: alt.esg_details?.social ?? 81.0,
                            governance: alt.esg_details?.governance ?? 78.2,
                            total: alt.esg_details?.total_esg_score ?? 77.2
                        },
                        shippingActivityScore: 84.1,
                        satelliteRefineryThroughput: "HIGH_INTENSITY"
                    });
                }

                if (data.market_microstructure_metrics) {
                    const micro: Record<string, any> = {};
                    Object.entries(data.market_microstructure_metrics).forEach(([ticker, val]: [string, any]) => {
                        micro[ticker] = {
                            spreadBps: val.spread?.spread_bps ?? 2.12,
                            imbalance: val.depth?.imbalance_ratio ?? 0.0,
                            volatilityRegime: val.volatility_regime ?? "NORMAL"
                        };
                    });
                    setMicrostructure(micro);
                }

                if (data.regional_exposures) {
                    setRegionalExposures(data.regional_exposures);
                }

                if (data.portfolio_exposures_summary) {
                    setCurrencyExposures(data.portfolio_exposures_summary);
                }
                setErrorMsg(null);
            } else {
                setErrorMsg(`Server returned status ${res.status}`);
            }
        } catch (e) {
            console.warn("Failed fetching snapshots, using offline fallback:", e);
            setErrorMsg("Offline fallback mode active.");
        } finally {
            setIsLoading(false);
        }
    };

    useEffect(() => {
        fetchAssets();
        fetchLatestSnapshot();
    }, []);

    const handleConvert = async () => {
        try {
            const res = await fetch(`${API_BASE}/convert`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    amount: convertAmount,
                    from_currency: fromCurr,
                    to_currency: toCurr
                })
            });
            if (res.ok) {
                const data = await res.json();
                setConvertedVal(data.converted_amount);
            } else {
                fallbackLocalConvert();
            }
        } catch (e) {
            console.warn("Convert API error, using static fallback:", e);
            fallbackLocalConvert();
        }
    };

    const fallbackLocalConvert = () => {
        const rates: Record<string, number> = {
            "USD": 1.0,
            "INR": 83.0,
            "EUR": 0.92,
            "GBP": 0.79,
            "JPY": 155.0
        };
        const f = rates[fromCurr] || 1.0;
        const t = rates[toCurr] || 1.0;
        const result = (convertAmount / f) * t;
        setConvertedVal(result);
    };

    const handleRegisterAsset = async () => {
        if (!newTicker.trim() || !newName.trim()) return;
        try {
            const res = await fetch(`${API_BASE}/assets`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    ticker: newTicker,
                    name: newName,
                    asset_class: newClass,
                    primary_exchange: newExchange,
                    base_currency: newCurrency,
                    description: newDesc,
                    metadata_json: {}
                })
            });
            if (res.ok) {
                setNewTicker('');
                setNewName('');
                setNewDesc('');
                fetchAssets();
            } else {
                const err = await res.json();
                alert("Error registering asset: " + (err.detail || "Server rejected"));
            }
        } catch (e) {
            console.error("Register asset error:", e);
            alert("Network error. Could not register asset.");
        }
    };

    const handleRecompileSnapshot = async () => {
        setIsSeeding(true);
        try {
            const res = await fetch(`${API_BASE}/snapshots`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    session_statuses: { "NSE": "OPEN", "BSE": "OPEN", "NYSE": "OPEN", "NASDAQ": "OPEN", "LSE": "CLOSED", "CME": "OPEN" },
                    prices_series: {
                        "AAPL": [181.0, 183.0, 185.0],
                        "RELIANCE": [2410.0, 2415.0, 2420.0],
                        "BTC": [66000.0, 66300.0, 66700.0],
                        "US10Y": [4.25, 4.28, 4.30],
                        "GC": [2330.0, 2335.0, 2340.0]
                    },
                    sector_indices: {
                        "Technology": [121.0, 122.0, 123.5],
                        "Financials": [101.0, 101.5, 102.2],
                        "Healthcare": [109.0, 110.0, 109.8],
                        "Energy": [96.0, 97.0, 98.2],
                        "Utilities": [84.0, 84.5, 83.9]
                    },
                    sentiment_scores: [0.30, 0.45, 0.15],
                    esg_profile: { "env": 75.0, "soc": 80.0, "gov": 79.0 },
                    macro_indicators: { "gdp": 0.032, "inflation": 0.022, "interest": 0.042 },
                    book_asks: {
                        "AAPL": [[185.2, 120.0]],
                        "RELIANCE": [[2420.5, 180.0]],
                        "BTC": [[66720.0, 2.0]],
                        "US10Y": [[4.305, 800.0]],
                        "GC": [[2340.5, 40.0]]
                    },
                    book_bids: {
                        "AAPL": [[185.0, 140.0]],
                        "RELIANCE": [[2419.5, 220.0]],
                        "BTC": [[66680.0, 1.8]],
                        "US10Y": [[4.295, 950.0]],
                        "GC": [[2339.5, 60.0]]
                    },
                    asset_weights: { "AAPL": 0.25, "RELIANCE": 0.25, "BTC": 0.25, "US10Y": 0.15, "GC": 0.10 },
                    asset_regions: { "AAPL": "Americas", "RELIANCE": "Asia", "BTC": "Americas", "US10Y": "Americas", "GC": "Americas" },
                    assets_value: { "AAPL": 250000.0, "RELIANCE": 19800000.0, "BTC": 250000.0, "US10Y": 150000.0, "GC": 100000.0 },
                    assets_currency: { "AAPL": "USD", "RELIANCE": "INR", "BTC": "USD", "US10Y": "USD", "GC": "USD" },
                    historical_vols: [0.11, 0.13, 0.12, 0.14, 0.13, 0.12, 0.14, 0.13, 0.11, 0.12, 0.14],
                    calculation_version: "1.1.0"
                })
            });
            if (res.ok) {
                await fetchLatestSnapshot();
            } else {
                alert("Error recalculating snapshot.");
            }
        } catch (e) {
            console.error("Compile snapshot error:", e);
            alert("Network error compiling snapshot.");
        } finally {
            setIsSeeding(false);
        }
    };

    return (
        <div className="min-h-screen text-slate-100 p-6 space-y-6" style={{ background: 'linear-gradient(135deg, #0f1624 0%, #050810 100%)' }}>

            {/* Header */}
            <div className="flex flex-col md:flex-row md:items-center justify-between p-6 rounded-2xl border border-slate-800 bg-slate-900/40 backdrop-blur-md">
                <div>
                    <h1 className="text-3xl font-extrabold tracking-tight bg-gradient-to-r from-emerald-400 to-teal-300 bg-clip-text text-transparent flex items-center gap-2">
                        <Globe className="h-8 w-8 text-emerald-400 animate-spin-slow" /> Global Asset Intelligence
                    </h1>
                    <p className="text-slate-400 text-sm mt-1">
                        Authoritative snapshot of cross-market correlations, multi-currency valuations, alternative ESG metrics, and microstructure liquidity regimes.
                    </p>
                </div>

                <div className="mt-4 md:mt-0 flex gap-3 text-xs font-mono">
                    <button
                        onClick={handleRecompileSnapshot}
                        disabled={isSeeding}
                        className="bg-amber-600 hover:bg-amber-700 disabled:bg-slate-800 text-white font-bold px-4 py-2 rounded-xl transition flex items-center gap-1.5"
                    >
                        <RefreshCw className={`h-3.5 w-3.5 ${isSeeding ? 'animate-spin' : ''}`} />
                        {isSeeding ? 'Recompiling...' : 'Recalculate Snapshot'}
                    </button>
                    <div className="flex items-center gap-2 bg-slate-950/60 px-3.5 py-2 border border-slate-800 rounded-xl">
                        <span className="h-2 w-2 rounded-full bg-emerald-500 animate-ping"></span>
                        <span className="text-slate-350">Data Score: 0.98 (Excellent)</span>
                    </div>
                </div>
            </div>

            {/* Session indicators */}
            <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-6 gap-3">
                {Object.entries(sessions).map(([exch, stat]) => (
                    <div key={exch} className="bg-slate-950/40 border border-slate-850 px-4 py-3 rounded-xl flex justify-between items-center">
                        <span className="text-xs font-bold text-slate-400">{exch}</span>
                        <span className={`text-[10px] uppercase font-mono px-2 py-0.5 rounded-full font-extrabold ${stat === 'OPEN' ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30' : 'bg-red-500/20 text-red-400 border border-red-500/30'}`}>
                            {stat}
                        </span>
                    </div>
                ))}
            </div>

            {/* Navigation Tabs */}
            <div className="flex flex-wrap gap-2 border-b border-slate-800 pb-px">
                <button
                    onClick={() => setActiveTab('workspace')}
                    className={`px-4 py-2.5 text-sm font-bold border-b-2 transition ${activeTab === 'workspace' ? 'border-emerald-400 text-emerald-400' : 'border-transparent text-slate-400 hover:text-slate-200'}`}
                >
                    Universal Asset Workspace
                </button>
                <button
                    onClick={() => setActiveTab('correlation')}
                    className={`px-4 py-2.5 text-sm font-bold border-b-2 transition ${activeTab === 'correlation' ? 'border-emerald-400 text-emerald-400' : 'border-transparent text-slate-400 hover:text-slate-200'}`}
                >
                    Cross-Asset Correlation
                </button>
                <button
                    onClick={() => setActiveTab('altdata')}
                    className={`px-4 py-2.5 text-sm font-bold border-b-2 transition ${activeTab === 'altdata' ? 'border-emerald-400 text-emerald-400' : 'border-transparent text-slate-400 hover:text-slate-200'}`}
                >
                    Alternative & FX Normalizer
                </button>
                <button
                    onClick={() => setActiveTab('microstructure')}
                    className={`px-4 py-2.5 text-sm font-bold border-b-2 transition ${activeTab === 'microstructure' ? 'border-emerald-400 text-emerald-400' : 'border-transparent text-slate-400 hover:text-slate-200'}`}
                >
                    Microstructure & Exposures
                </button>
            </div>

            {/* Main Tabs Area */}
            <div className="space-y-6">

                {/* Tab 1: Universal Asset Workspace */}
                {activeTab === 'workspace' && (
                    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

                        {/* Left column: Universal asset registry */}
                        <div className="lg:col-span-2 border border-slate-800 bg-slate-950/30 rounded-2xl p-5 space-y-4">
                            <div className="flex justify-between items-center">
                                <h3 className="text-md font-bold text-slate-200 flex items-center gap-1.5">
                                    <Database className="h-4.5 w-4.5 text-emerald-400" /> Universal Asset Registry
                                </h3>
                                <span className="text-[10px] text-slate-455 font-mono">5 items loaded</span>
                            </div>

                            <div className="overflow-x-auto">
                                <table className="w-full text-left text-xs font-mono">
                                    <thead>
                                        <tr className="border-b border-slate-800 text-slate-500 uppercase">
                                            <th className="pb-3 text-slate-400 font-bold">Ticker</th>
                                            <th className="pb-3 text-slate-400 font-bold">Name</th>
                                            <th className="pb-3 text-slate-400 font-bold">Class</th>
                                            <th className="pb-3 text-slate-400 font-bold">Exchange</th>
                                            <th className="pb-3 text-slate-400 font-bold">Base Currency</th>
                                        </tr>
                                    </thead>
                                    <tbody className="divide-y divide-slate-875/30">
                                        {assets.map(a => (
                                            <tr key={a.id} className="hover:bg-slate-900/10">
                                                <td className="py-3 text-emerald-400 font-bold">{a.ticker}</td>
                                                <td className="py-3 text-slate-200">{a.name}</td>
                                                <td className="py-3 text-slate-350">{a.asset_class}</td>
                                                <td className="py-3 text-slate-350">{a.primary_exchange}</td>
                                                <td className="py-3 font-semibold">{a.base_currency}</td>
                                            </tr>
                                        ))}
                                    </tbody>
                                </table>
                            </div>
                        </div>

                        {/* Right column: Action panel to register instrument */}
                        <div className="border border-slate-800 bg-slate-950/30 rounded-2xl p-5 space-y-4">
                            <h3 className="text-md font-bold text-slate-200 flex items-center gap-1.5">
                                <Zap className="h-4.5 w-4.5 text-emerald-400" /> Register Instrument
                            </h3>
                            <p className="text-xs text-slate-455">Add custom index trackers, binary products, or token assets natively.</p>

                            <div className="space-y-3 text-xs">
                                <div>
                                    <label className="text-[10px] text-slate-500 uppercase font-bold block mb-1">Ticker ID</label>
                                    <input
                                        value={newTicker}
                                        onChange={e => setNewTicker(e.target.value)}
                                        className="w-full bg-slate-900 border border-slate-800 px-3 py-2 rounded-xl text-slate-200"
                                        placeholder="e.g. INFY"
                                    />
                                </div>
                                <div>
                                    <label className="text-[10px] text-slate-500 uppercase font-bold block mb-1">Asset Name</label>
                                    <input
                                        value={newName}
                                        onChange={e => setNewName(e.target.value)}
                                        className="w-full bg-slate-900 border border-slate-800 px-3 py-2 rounded-xl text-slate-200"
                                        placeholder="e.g. Infosys Ltd."
                                    />
                                </div>
                                <div>
                                    <label className="text-[10px] text-slate-500 uppercase font-bold block mb-1">Asset Class</label>
                                    <select
                                        value={newClass}
                                        onChange={e => setNewClass(e.target.value)}
                                        className="w-full bg-slate-900 border border-slate-800 px-3 py-2 rounded-xl text-slate-200"
                                    >
                                        <option>Equities</option>
                                        <option>Derivatives</option>
                                        <option>Digital Assets</option>
                                        <option>Forex</option>
                                        <option>Commodities</option>
                                        <option>Custom Instruments</option>
                                    </select>
                                </div>
                                <div>
                                    <label className="text-[10px] text-slate-500 uppercase font-bold block mb-1">Exchange</label>
                                    <input
                                        value={newExchange}
                                        onChange={e => setNewExchange(e.target.value)}
                                        className="w-full bg-slate-900 border border-slate-800 px-3 py-2 rounded-xl text-slate-200"
                                        placeholder="e.g. NSE"
                                    />
                                </div>
                                <div>
                                    <label className="text-[10px] text-slate-500 uppercase font-bold block mb-1">Base Currency</label>
                                    <input
                                        value={newCurrency}
                                        onChange={e => setNewCurrency(e.target.value)}
                                        className="w-full bg-slate-900 border border-slate-800 px-3 py-2 rounded-xl text-slate-200"
                                        placeholder="e.g. INR"
                                    />
                                </div>
                                <div>
                                    <label className="text-[10px] text-slate-500 uppercase font-bold block mb-1">Description</label>
                                    <input
                                        value={newDesc}
                                        onChange={e => setNewDesc(e.target.value)}
                                        className="w-full bg-slate-900 border border-slate-800 px-3 py-2 rounded-xl text-slate-200"
                                        placeholder="e.g. Tech Services Giant"
                                    />
                                </div>
                                <button
                                    onClick={handleRegisterAsset}
                                    className="w-full bg-emerald-600 hover:bg-emerald-700 text-white font-bold py-2.5 rounded-xl transition mt-2"
                                >
                                    Register Asset Ticker
                                </button>
                            </div>
                        </div>

                    </div>
                )}

                {/* Tab 2: Cross-Asset Correlation */}
                {activeTab === 'correlation' && (
                    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

                        {/* Correlation matrix representation */}
                        <div className="lg:col-span-2 border border-slate-800 bg-slate-950/30 rounded-2xl p-5 space-y-4">
                            <div>
                                <h3 className="text-md font-bold text-slate-200 flex items-center gap-1.5">
                                    <LineChart className="h-4.5 w-4.5 text-emerald-400" /> Pearson Return Correlation Map
                                </h3>
                                <p className="text-xs text-slate-455 mt-1 font-mono">Dynamic alignment of normalized percent returns.</p>
                            </div>

                            <div className="overflow-x-auto">
                                <table className="w-full text-center text-xs font-mono">
                                    <thead>
                                        <tr className="border-b border-slate-800 text-slate-500 uppercase text-left">
                                            <th className="pb-3 text-slate-400 font-bold text-left">Asset</th>
                                            {Object.keys(correlations).map(k => (
                                                <th key={k} className="pb-3 text-slate-400 font-bold text-center">{k}</th>
                                            ))}
                                        </tr>
                                    </thead>
                                    <tbody className="divide-y divide-slate-875/30">
                                        {Object.entries(correlations).map(([rowKey, colData]) => (
                                            <tr key={rowKey} className="hover:bg-slate-900/10">
                                                <td className="py-4 text-emerald-400 font-bold text-left">{rowKey}</td>
                                                {Object.entries(colData).map(([colKey, val]) => {
                                                    let color = "text-slate-350";
                                                    if (val >= 0.70) color = "text-emerald-400 font-bold";
                                                    else if (val <= -0.30) color = "text-red-400 font-bold";

                                                    return (
                                                        <td key={colKey} className={`py-4 text-sm font-semibold ${color}`}>
                                                            {val >= 0 ? '+' : ''}{val.toFixed(2)}
                                                        </td>
                                                    );
                                                })}
                                            </tr>
                                        ))}
                                    </tbody>
                                </table>
                            </div>
                        </div>

                        {/* Sector rotations indicators */}
                        <div className="border border-slate-800 bg-slate-950/30 rounded-2xl p-5 space-y-4">
                            <h3 className="text-md font-bold text-slate-200 flex items-center gap-1.5">
                                <Compass className="h-4.5 w-4.5 text-emerald-400" /> Sector Rotation Momentum
                            </h3>
                            <p className="text-xs text-slate-455">Momentum comparison (current price / 30-day moving average).</p>

                            <div className="space-y-3 font-mono text-xs">
                                {Object.entries(sectorRotations).map(([sector, score]) => (
                                    <div key={sector} className="flex justify-between border-b border-slate-900 pb-2.5">
                                        <span className="text-slate-400">{sector}</span>
                                        <span className={`font-bold ${score >= 0.50 ? 'text-emerald-400' : score < 0 ? 'text-red-400' : 'text-slate-200'}`}>
                                            {(score * 100).toFixed(0)}%
                                        </span>
                                    </div>
                                ))}
                            </div>
                        </div>

                    </div>
                )}

                {/* Tab 3: Alternative & FX Normalizer */}
                {activeTab === 'altdata' && (
                    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">

                        {/* Currency Conversions */}
                        <div className="border border-slate-800 bg-slate-950/30 rounded-2xl p-5 space-y-4">
                            <h3 className="text-md font-bold text-slate-200 flex items-center gap-1.5">
                                <DollarSign className="h-4.5 w-4.5 text-emerald-400" /> Currency Normalizer Engine
                            </h3>
                            <p className="text-xs text-slate-455">Normalize asset prices instantly across benchmark capital pools.</p>

                            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs">
                                <div>
                                    <label className="text-[10px] text-slate-500 uppercase font-bold block mb-1">Convert Value</label>
                                    <input
                                        type="number"
                                        value={convertAmount}
                                        onChange={e => setConvertAmount(Number(e.target.value))}
                                        className="w-full bg-slate-900 border border-slate-800 px-3 py-2 rounded-xl text-slate-200"
                                    />
                                </div>
                                <div>
                                    <label className="text-[10px] text-slate-500 uppercase font-bold block mb-1">From Currency</label>
                                    <select
                                        value={fromCurr}
                                        onChange={e => setFromCurr(e.target.value)}
                                        className="w-full bg-slate-900 border border-slate-800 px-3 py-2 rounded-xl text-slate-200"
                                    >
                                        <option>USD</option>
                                        <option>INR</option>
                                        <option>EUR</option>
                                        <option>GBP</option>
                                        <option>JPY</option>
                                    </select>
                                </div>
                                <div>
                                    <label className="text-[10px] text-slate-500 uppercase font-bold block mb-1">To Currency</label>
                                    <select
                                        value={toCurr}
                                        onChange={e => setToCurr(e.target.value)}
                                        className="w-full bg-slate-900 border border-slate-800 px-3 py-2 rounded-xl text-slate-200"
                                    >
                                        <option>INR</option>
                                        <option>USD</option>
                                        <option>EUR</option>
                                        <option>GBP</option>
                                        <option>JPY</option>
                                    </select>
                                </div>
                            </div>

                            <div className="flex gap-2">
                                <button
                                    onClick={handleConvert}
                                    className="bg-emerald-600 hover:bg-emerald-700 text-white font-bold px-4 py-2.5 rounded-xl text-xs transition flex-1 flex items-center justify-center gap-1.5"
                                >
                                    <RefreshCw className="h-3.5 w-3.5" /> Recalculate Base Normalization
                                </button>
                            </div>

                            <div className="p-4 bg-slate-950/60 border border-slate-900 rounded-xl text-center">
                                <div className="text-[10px] text-slate-500 uppercase tracking-widest font-bold">Normalized Valuation</div>
                                <div className="text-2xl font-extrabold text-emerald-450 mt-1 select-all">
                                    {convertedVal.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })} {toCurr}
                                </div>
                            </div>
                        </div>

                        {/* Alternative Data metrics */}
                        <div className="border border-slate-800 bg-slate-950/30 rounded-2xl p-5 space-y-4">
                            <h3 className="text-md font-bold text-slate-200 flex items-center gap-1.5">
                                <Smile className="h-4.5 w-4.5 text-emerald-400" /> Economic & Alternative Intelligence
                            </h3>

                            <div className="grid grid-cols-2 gap-4 text-xs font-mono">
                                <div className="bg-slate-900/30 border border-slate-900 p-4 rounded-xl">
                                    <span className="text-slate-500 font-bold">News Sentiment (24H)</span>
                                    <div className="text-lg font-bold text-emerald-400 mt-1">+{alternativeData.averageSentiment.toFixed(2)}</div>
                                </div>
                                <div className="bg-slate-900/30 border border-slate-900 p-4 rounded-xl">
                                    <span className="text-slate-500 font-bold">Macro Regime</span>
                                    <div className="text-lg font-bold text-slate-200 mt-1">{alternativeData.macroRegime}</div>
                                </div>
                            </div>

                            {/* ESG */}
                            <div className="bg-slate-900/30 border border-slate-900 p-4 rounded-xl space-y-3 text-xs">
                                <div className="flex justify-between items-center text-[10px] text-slate-400 uppercase font-bold tracking-wider">
                                    <span>Cross-Asset ESG Score</span>
                                    <span className="text-emerald-400 font-mono">{alternativeData.esg.total} Index</span>
                                </div>
                                <div className="grid grid-cols-3 gap-2 text-center text-[10px] font-mono">
                                    <div className="border-r border-slate-850">
                                        <div className="text-slate-500">Environmental</div>
                                        <div className="text-slate-200 font-bold mt-0.5">{alternativeData.esg.environmental}</div>
                                    </div>
                                    <div className="border-r border-slate-850">
                                        <div className="text-slate-500">Social</div>
                                        <div className="text-slate-200 font-bold mt-0.5">{alternativeData.esg.social}</div>
                                    </div>
                                    <div>
                                        <div className="text-slate-500">Governance</div>
                                        <div className="text-slate-200 font-bold mt-0.5">{alternativeData.esg.governance}</div>
                                    </div>
                                </div>
                            </div>
                        </div>

                    </div>
                )}

                {/* Tab 4: Microstructure & Exposures */}
                {activeTab === 'microstructure' && (
                    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">

                        {/* Orderflows/spreads */}
                        <div className="border border-slate-800 bg-slate-950/30 rounded-2xl p-5 space-y-4">
                            <h3 className="text-md font-bold text-slate-200 flex items-center gap-1.5">
                                <Activity className="h-4.5 w-4.5 text-emerald-400" /> High-Freq Microstructure Engine
                            </h3>
                            <p className="text-xs text-slate-455">Order book spreads and liquidity imbalances updated real-time.</p>

                            <div className="space-y-3 text-xs font-mono">
                                {Object.entries(microstructure).map(([ticker, metrics]) => (
                                    <div key={ticker} className="bg-slate-900/30 border border-slate-900 p-4 rounded-xl space-y-2">
                                        <div className="flex justify-between items-center text-slate-200">
                                            <span className="font-extrabold">{ticker}</span>
                                            <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${metrics.volatilityRegime === 'HIGH_VOLATILITY' ? 'bg-red-500/20 text-red-400' : 'bg-emerald-500/20 text-emerald-400'}`}>
                                                {metrics.volatilityRegime}
                                            </span>
                                        </div>
                                        <div className="grid grid-cols-2 gap-4 text-[10px] text-slate-400">
                                            <div>
                                                <span>Average Bid-Ask Spread:</span>{' '}
                                                <span className="text-slate-200 font-bold">{metrics.spreadBps} bps</span>
                                            </div>
                                            <div>
                                                <span>Book Depth Imbalance:</span>{' '}
                                                <span className={`font-bold ${metrics.imbalance >= 0 ? 'text-emerald-400' : 'text-red-400'}`}>
                                                    {(metrics.imbalance * 100).toFixed(0)}%
                                                </span>
                                            </div>
                                        </div>
                                    </div>
                                ))}
                            </div>
                        </div>

                        {/* Geography & currency exposures */}
                        <div className="border border-slate-800 bg-slate-950/30 rounded-2xl p-5 space-y-4">
                            <h3 className="text-md font-bold text-slate-200 flex items-center gap-1.5">
                                <PieChart className="h-4.5 w-4.5 text-emerald-400" /> Geographic & Currency Exposures
                            </h3>
                            <p className="text-xs text-slate-455">Aggregated distributions across global regional pools.</p>

                            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs font-mono">
                                <div className="bg-slate-900/30 border border-slate-900 p-4 rounded-xl space-y-2">
                                    <span className="text-[10px] text-slate-500 uppercase font-bold tracking-wider">Geographic Region</span>
                                    <div className="space-y-1 mt-1 text-[11px]">
                                        {Object.entries(regionalExposures).map(([region, score]) => (
                                            <div key={region} className="flex justify-between">
                                                <span className="text-slate-400">{region}</span>
                                                <span className="text-slate-200 font-bold">{(score * 100).toFixed(1)}%</span>
                                            </div>
                                        ))}
                                    </div>
                                </div>
                                <div className="bg-slate-900/30 border border-slate-900 p-4 rounded-xl space-y-2">
                                    <span className="text-[10px] text-slate-500 uppercase font-bold tracking-wider">Normalized Currency Value ({currencyExposures.total_value_base ? `${fromCurr} ${currencyExposures.total_value_base.toLocaleString()}` : "Base Pool"})</span>
                                    <div className="space-y-1 mt-1 text-[11px]">
                                        {Object.entries(currencyExposures.currency_distribution_pct || {}).map(([curr, score]: [string, any]) => (
                                            <div key={curr} className="flex justify-between">
                                                <span className="text-slate-400">{curr}</span>
                                                <span className="text-slate-200 font-bold">{(score * 100).toFixed(1)}%</span>
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            </div>
                        </div>

                    </div>
                )}

            </div>

        </div>
    );
}
