"use client";

import React, { useEffect, useState, useRef } from "react";
import { marketClient, TickData } from "../../../lib/market-client";
import { authClient } from "../../../lib/auth-client";
import { Search, Plus, Trash2, Wifi, WifiOff, RefreshCw, X, TrendingUp, TrendingDown } from "lucide-react";
import { toast } from "sonner";

interface Instrument {
    id: string;
    symbol: string;
    exchange: string;
    name: string | null;
    instrument_type: string;
}

export default function MarketWatchWidget() {
    const [isConnected, setIsConnected] = useState(false);
    const [subscribedSymbols, setSubscribedSymbols] = useState<string[]>([
        "NSE:RELIANCE",
        "NSE:TCS",
        "NSE:INFY",
        "NSE:NIFTY",
    ]);
    const [ticks, setTicks] = useState<Record<string, TickData>>({});
    const [previousPrices, setPreviousPrices] = useState<Record<string, number>>({});
    const [flashStates, setFlashStates] = useState<Record<string, "up" | "down" | null>>({});

    // Search state
    const [showSearchModal, setShowSearchModal] = useState(false);
    const [searchQuery, setSearchQuery] = useState("");
    const [searchResults, setSearchResults] = useState<Instrument[]>([]);
    const [isSearching, setIsSearching] = useState(false);

    // Timeouts for clearing price flashes
    const flashTimeouts = useRef<Record<string, NodeJS.Timeout>>({});

    useEffect(() => {
        // 1. Establish pipeline connection
        marketClient.connect();

        // 2. Track connection state
        const unsubscribeStatus = marketClient.addStatusListener((connected) => {
            setIsConnected(connected);
        });

        // 3. Track live quotes
        const unsubscribeTicks = marketClient.addTickListener((tick) => {
            const key = `${tick.exchange}:${tick.symbol}`.toUpperCase();

            setTicks((prev) => {
                const lastTick = prev[key];
                const prevPrice = lastTick ? lastTick.last_price : tick.last_price;

                // Track directional walk
                if (tick.last_price !== prevPrice) {
                    setPreviousPrices((prevPrices) => ({
                        ...prevPrices,
                        [key]: prevPrice,
                    }));

                    const direction = tick.last_price > prevPrice ? "up" : "down";
                    setFlashStates((prevFlashes) => ({
                        ...prevFlashes,
                        [key]: direction,
                    }));

                    // Clear flash class after 600ms
                    if (flashTimeouts.current[key]) {
                        clearTimeout(flashTimeouts.current[key]);
                    }
                    flashTimeouts.current[key] = setTimeout(() => {
                        setFlashStates((prevFlashes) => ({
                            ...prevFlashes,
                            [key]: null,
                        }));
                    }, 600);
                }

                return {
                    ...prev,
                    [key]: tick,
                };
            });
        });

        return () => {
            unsubscribeStatus();
            unsubscribeTicks();
            // Clean timeouts
            // eslint-disable-next-line react-hooks/exhaustive-deps
            Object.values(flashTimeouts.current).forEach(clearTimeout);
        };
    }, []);

    // Update subscriber subscriptions
    useEffect(() => {
        if (subscribedSymbols.length > 0) {
            marketClient.subscribe(subscribedSymbols);
        }
        return () => {
            if (subscribedSymbols.length > 0) {
                marketClient.unsubscribe(subscribedSymbols);
            }
        };
    }, [subscribedSymbols]);

    const handleSearch = async () => {
        if (!searchQuery.trim()) return;
        setIsSearching(true);
        try {
            const response = await authClient.get("/market-data/instruments", {
                params: { q: searchQuery },
            });
            setSearchResults(response.data);
        } catch {
            toast.error("Failed to query instruments database.");
        } finally {
            setIsSearching(false);
        }
    };

    const handleAddSymbol = (exchange: string, symbol: string) => {
        const key = `${exchange}:${symbol}`.toUpperCase();
        if (subscribedSymbols.includes(key)) {
            toast.info(`${symbol} is already in your watchlist.`);
            return;
        }
        setSubscribedSymbols((prev) => [...prev, key]);
        toast.success(`Subscribed to ${key}`);
        setShowSearchModal(false);
        setSearchQuery("");
        setSearchResults([]);
    };

    const handleRemoveSymbol = (key: string) => {
        marketClient.unsubscribe([key]);
        setSubscribedSymbols((prev) => prev.filter((s) => s !== key));
        setTicks((prev) => {
            const copy = { ...prev };
            delete copy[key];
            return copy;
        });
        setPreviousPrices((prev) => {
            const copy = { ...prev };
            delete copy[key];
            return copy;
        });
    };

    const calculateChangePercent = (key: string, currentPrice: number) => {
        const prev = previousPrices[key];
        if (!prev) return 0.0;
        const diff = currentPrice - prev;
        return (diff / prev) * 100.0;
    };

    return (
        <div className="h-full flex flex-col bg-white dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl overflow-hidden shadow-sm">
            {/* Widget Header bar */}
            <div className="flex items-center justify-between px-4 py-3 border-b border-slate-100 dark:border-slate-900 bg-slate-50/50 dark:bg-slate-950">
                <div className="flex items-center gap-2">
                    <div className="flex items-center justify-center p-1.5 rounded-lg bg-violet-50 dark:bg-violet-950/30 text-violet-650 dark:text-violet-400">
                        <RefreshCw className={`h-4 w-4 ${isConnected ? "animate-spin" : ""}`} style={{ animationDuration: "12s" }} />
                    </div>
                    <div>
                        <h2 className="font-bold text-sm text-slate-850 dark:text-slate-200">Market Watch</h2>
                        <div className="flex items-center gap-1 mt-0.5">
                            {isConnected ? (
                                <>
                                    <Wifi className="h-3 w-3 text-emerald-500" />
                                    <span className="text-[10px] font-semibold text-emerald-600 dark:text-emerald-500">Live Streaming</span>
                                </>
                            ) : (
                                <>
                                    <WifiOff className="h-3 w-3 text-rose-500 animate-pulse" />
                                    <span className="text-[10px] font-semibold text-rose-500">Disconnected</span>
                                </>
                            )}
                        </div>
                    </div>
                </div>

                <button
                    onClick={() => setShowSearchModal(true)}
                    className="flex items-center gap-1 text-[11px] font-bold px-2 py-1.5 bg-violet-600 text-white rounded-lg hover:bg-violet-500 transition-colors shadow-sm"
                >
                    <Plus className="h-3.5 w-3.5" />
                    Add Symbol
                </button>
            </div>

            {/* Symbol Table */}
            <div className="flex-1 overflow-y-auto">
                {subscribedSymbols.length === 0 ? (
                    <div className="h-full flex flex-col items-center justify-center text-center p-6 text-slate-400">
                        <p className="text-xs">No active subscriptions registered.</p>
                        <p className="text-[10px] mt-1 text-slate-500">Click Add Symbol to search contracts.</p>
                    </div>
                ) : (
                    <table className="w-full text-left text-xs border-collapse">
                        <thead>
                            <tr className="border-b border-slate-100 dark:border-slate-900 bg-slate-50/20 text-slate-400 font-medium">
                                <th className="py-2.5 px-4 font-semibold text-[10px] uppercase">Symbol</th>
                                <th className="py-2.5 px-2 font-semibold text-[10px] uppercase text-right">LTP</th>
                                <th className="py-2.5 px-2 font-semibold text-[10px] uppercase text-right">Change%</th>
                                <th className="py-2.5 px-2 font-semibold text-[10px] uppercase text-right">Bid/Ask</th>
                                <th className="py-2.5 px-2 font-semibold text-[10px] uppercase text-right">Volume</th>
                                <th className="py-2.5 px-4 text-right"></th>
                            </tr>
                        </thead>
                        <tbody>
                            {subscribedSymbols.map((key) => {
                                const tick = ticks[key];
                                const parts = key.split(":");
                                const exchange = parts[0];
                                const symbol = parts[1];
                                const flash = flashStates[key];
                                const currentPrice = tick ? tick.last_price : 0.0;
                                const changePct = calculateChangePercent(key, currentPrice);

                                let priceBgClass = "transition-all duration-300";
                                if (flash === "up") priceBgClass = "bg-emerald-50 dark:bg-emerald-950/30 text-emerald-600 dark:text-emerald-400 font-bold " + priceBgClass;
                                else if (flash === "down") priceBgClass = "bg-rose-50 dark:bg-rose-950/30 text-rose-600 dark:text-rose-450 font-bold " + priceBgClass;

                                return (
                                    <tr
                                        key={key}
                                        className="border-b border-slate-100 dark:border-slate-900 last:border-0 hover:bg-slate-50/40 dark:hover:bg-slate-950/30"
                                    >
                                        {/* Symbol */}
                                        <td className="py-3 px-4">
                                            <div className="font-bold text-slate-800 dark:text-slate-250">{symbol}</div>
                                            <div className="text-[10px] text-slate-400">{exchange}</div>
                                        </td>

                                        {/* LTP */}
                                        <td className={`py-3 px-2 text-right ${priceBgClass}`}>
                                            {tick ? currentPrice.toFixed(2) : "—"}
                                        </td>

                                        {/* Change % */}
                                        <td className="py-3 px-2 text-right font-medium">
                                            {tick ? (
                                                <span className={`inline-flex items-center gap-0.5 ${changePct >= 0 ? "text-emerald-600 dark:text-emerald-500" : "text-rose-550 dark:text-rose-450"}`}>
                                                    {changePct >= 0 ? <TrendingUp className="h-3 w-3" /> : <TrendingDown className="h-3 w-3" />}
                                                    {changePct >= 0 ? "+" : ""}
                                                    {changePct.toFixed(2)}%
                                                </span>
                                            ) : (
                                                <span className="text-slate-400">—</span>
                                            )}
                                        </td>

                                        {/* Bid / Ask */}
                                        <td className="py-3 px-2 text-right text-slate-500">
                                            {tick && tick.bid_price && tick.ask_price ? (
                                                <div className="text-[10px]">
                                                    <span>{tick.bid_price.toFixed(1)}</span>
                                                    <span className="mx-1 text-slate-350 dark:text-slate-700">/</span>
                                                    <span>{tick.ask_price.toFixed(1)}</span>
                                                </div>
                                            ) : (
                                                <span className="text-slate-400">—</span>
                                            )}
                                        </td>

                                        {/* Volume */}
                                        <td className="py-3 px-2 text-right text-slate-500">
                                            {tick ? tick.volume.toLocaleString() : "—"}
                                        </td>

                                        {/* Remove Action */}
                                        <td className="py-3 px-4 text-right">
                                            <button
                                                onClick={() => handleRemoveSymbol(key)}
                                                className="text-slate-400 hover:text-rose-500 p-1.5 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-900 transition-colors"
                                                title="Remove Symbol"
                                            >
                                                <Trash2 className="h-3.5 w-3.5" />
                                            </button>
                                        </td>
                                    </tr>
                                );
                            })}
                        </tbody>
                    </table>
                )}
            </div>

            {/* Search Modal Backdrop */}
            {showSearchModal && (
                <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/40 backdrop-blur-xs p-4">
                    <div className="w-full max-w-lg bg-white dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl shadow-xl overflow-hidden flex flex-col max-h-[80vh]">
                        {/* Modal Title */}
                        <div className="flex items-center justify-between px-4 py-3 border-b border-slate-150 dark:border-slate-850">
                            <h3 className="font-bold text-sm text-slate-900 dark:text-slate-100">Subscribe Instruments</h3>
                            <button
                                onClick={() => {
                                    setShowSearchModal(false);
                                    setSearchQuery("");
                                    setSearchResults([]);
                                }}
                                className="text-slate-400 hover:text-slate-600 dark:hover:text-slate-200"
                            >
                                <X className="h-4.5 w-4.5" />
                            </button>
                        </div>

                        {/* Modal Search Input */}
                        <div className="p-4 border-b border-slate-100 dark:border-slate-900 bg-slate-50/20">
                            <div className="flex gap-2">
                                <div className="relative flex-1">
                                    <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-slate-400" />
                                    <input
                                        type="text"
                                        value={searchQuery}
                                        onChange={(e) => setSearchQuery(e.target.value)}
                                        placeholder="Search by symbol or name (e.g. RELIANCE, AAPL)..."
                                        onKeyDown={(e) => e.key === "Enter" && handleSearch()}
                                        className="w-full pl-9 pr-3 py-2 rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-950 text-xs focus:outline-none focus:ring-1 focus:ring-violet-650"
                                    />
                                </div>
                                <button
                                    onClick={handleSearch}
                                    disabled={isSearching}
                                    className="px-3 bg-violet-650 hover:bg-violet-600 text-white rounded-lg text-xs font-semibold py-2 transition-colors disabled:opacity-50"
                                >
                                    {isSearching ? "Searching..." : "Search"}
                                </button>
                            </div>
                        </div>

                        {/* Modal Results */}
                        <div className="flex-1 overflow-y-auto p-2 min-h-[150px]">
                            {searchResults.length === 0 ? (
                                <div className="h-full flex items-center justify-center text-slate-400 text-xs py-8">
                                    No instruments found. Press Search to query database.
                                </div>
                            ) : (
                                <div className="space-y-1">
                                    {searchResults.map((inst) => (
                                        <div
                                            key={inst.id}
                                            className="flex items-center justify-between p-2 rounded-lg hover:bg-slate-50 dark:hover:bg-slate-900 border border-transparent hover:border-slate-100 dark:hover:border-slate-850 cursor-pointer"
                                            onClick={() => handleAddSymbol(inst.exchange, inst.symbol)}
                                        >
                                            <div>
                                                <div className="flex items-center gap-1.5">
                                                    <span className="font-bold text-xs text-slate-850 dark:text-slate-200">{inst.symbol}</span>
                                                    <span className="text-[9px] font-semibold bg-slate-100 dark:bg-slate-900 text-slate-500 px-1 rounded-sm">
                                                        {inst.exchange}
                                                    </span>
                                                </div>
                                                <div className="text-[10px] text-slate-400 font-medium">{inst.name || inst.instrument_type}</div>
                                            </div>
                                            <button className="text-[10px] font-bold px-2 py-1 bg-violet-50 dark:bg-violet-950/20 text-violet-650 dark:text-violet-400 rounded-md hover:bg-violet-650 hover:text-white transition-colors">
                                                Add Watch
                                            </button>
                                        </div>
                                    ))}
                                </div>
                            )}
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}
