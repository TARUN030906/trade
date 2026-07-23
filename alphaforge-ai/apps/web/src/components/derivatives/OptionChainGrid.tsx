"use client";

import React from "react";
import { OptionChainItem, OptionContract } from "../../types/derivatives";

// Type definitions to mirror backend contracts
export interface OptionChainGridProps {
    optionChain: OptionChainItem[];
    spotPrice: number;
    atmStrike: number;
    selectedGreek: string;
    onGreekChange: (greek: string) => void;
}

export function OptionChainGrid({
    optionChain,
    spotPrice,
    atmStrike,
    selectedGreek,
    onGreekChange
}: OptionChainGridProps) {

    const formatNumber = (num: number, digits = 2) => {
        return num.toLocaleString(undefined, { minimumFractionDigits: digits, maximumFractionDigits: digits });
    };

    const formatOI = (num: number) => {
        if (num >= 100000) return (num / 100000).toFixed(2) + "L";
        if (num >= 1000) return (num / 1000).toFixed(1) + "k";
        return num.toString();
    };

    const renderGreekValue = (contract: OptionContract) => {
        switch (selectedGreek) {
            case "delta": return formatNumber(contract.delta);
            case "gamma": return contract.gamma.toFixed(5);
            case "theta": return formatNumber(contract.theta);
            case "vega": return formatNumber(contract.vega);
            case "rho": return formatNumber(contract.rho);
            case "charm": return contract.charm.toFixed(5);
            case "vanna": return formatNumber(contract.vanna);
            case "vomma": return formatNumber(contract.vomma);
            case "speed": return contract.speed.toFixed(5);
            case "color": return contract.color.toFixed(5);
            default: return formatNumber(contract.delta);
        }
    };

    return (
        <div className="w-full overflow-x-auto border border-zinc-800 bg-[#0c0c0e] rounded-xl">
            {/* Greek Selector bar */}
            <div className="flex justify-between items-center p-4 border-b border-zinc-800 bg-[#121215]">
                <div className="flex items-center space-x-2">
                    <span className="text-zinc-400 text-xs font-mono uppercase">Display Greek:</span>
                    <select
                        value={selectedGreek}
                        onChange={(e) => onGreekChange(e.target.value)}
                        className="bg-zinc-900 border border-zinc-700 text-zinc-100 text-xs px-2.5 py-1 rounded focus:outline-none focus:border-indigo-500 font-mono font-bold"
                    >
                        <option value="delta">Delta (Δ)</option>
                        <option value="gamma">Gamma (Γ)</option>
                        <option value="theta">Theta (Θ)</option>
                        <option value="vega">Vega (𝒱)</option>
                        <option value="rho">Rho (ρ)</option>
                        <option value="charm">Charm</option>
                        <option value="vanna">Vanna</option>
                        <option value="vomma">Vomma</option>
                        <option value="speed">Speed</option>
                        <option value="color">Color</option>
                    </select>
                </div>
                <div className="text-xs text-zinc-500 font-mono">
                    Underlying Spot: <span className="text-zinc-100 font-bold font-sans">${formatNumber(spotPrice)}</span>
                </div>
            </div>

            <table className="w-full border-collapse text-left text-xs font-mono min-w-[900px]">
                <thead>
                    <tr className="bg-zinc-900/60 text-zinc-400 border-b border-zinc-800 uppercase tracking-wider text-[10px]">
                        {/* Call columns */}
                        <th className="py-2 px-3 text-center text-indigo-400 bg-indigo-950/10">IV</th>
                        <th className="py-2 px-3 text-right bg-indigo-950/10">{selectedGreek.toUpperCase()}</th>
                        <th className="py-2 px-3 text-right bg-indigo-950/10">Vol</th>
                        <th className="py-2 px-3 text-right bg-indigo-950/10">OI</th>
                        <th className="py-2 px-3 text-right bg-indigo-950/10">LTP</th>
                        <th className="py-2 px-3 text-center bg-indigo-950/10 w-24">Bid / Ask</th>

                        {/* Strike column */}
                        <th className="py-2 px-4 text-center text-zinc-200 bg-zinc-900 font-bold border-x border-zinc-850">Strike</th>

                        {/* Put columns */}
                        <th className="py-2 px-3 text-center bg-emerald-950/10 w-24">Bid / Ask</th>
                        <th className="py-2 px-3 text-right bg-emerald-950/10">LTP</th>
                        <th className="py-2 px-3 text-right bg-emerald-950/10">OI</th>
                        <th className="py-2 px-3 text-right bg-emerald-950/10">Vol</th>
                        <th className="py-2 px-3 text-right bg-emerald-950/10">{selectedGreek.toUpperCase()}</th>
                        <th className="py-2 px-3 text-center text-emerald-400 bg-emerald-950/10">IV</th>
                    </tr>
                </thead>
                <tbody className="divide-y divide-zinc-900">
                    {optionChain.map((item) => {
                        const isATM = item.strike === atmStrike;
                        const isITMCall = item.strike < spotPrice;
                        const isITMPut = item.strike > spotPrice;

                        return (
                            <tr
                                key={item.strike}
                                className={`hover:bg-zinc-850/40 transition-colors ${isATM ? "bg-zinc-900/50 border-y-2 border-indigo-500/30" : ""}`}
                            >
                                {/* CALL CONTRACT */}
                                {item.call ? (
                                    <>
                                        <td className={`py-2 px-3 text-center text-indigo-400 font-sans font-medium ${isITMCall ? "bg-indigo-950/5" : ""}`}>
                                            {(item.call.implied_volatility * 100).toFixed(1)}%
                                        </td>
                                        <td className={`py-2 px-3 text-right text-zinc-300 ${isITMCall ? "bg-indigo-950/5" : ""}`}>
                                            {renderGreekValue(item.call)}
                                        </td>
                                        <td className={`py-2 px-3 text-right text-zinc-400 ${isITMCall ? "bg-indigo-950/5" : ""}`}>
                                            {formatOI(item.call.volume)}
                                        </td>
                                        <td className={`py-2 px-3 text-right ${item.call.oi_change >= 0 ? "text-emerald-500" : "text-rose-500"} ${isITMCall ? "bg-indigo-950/5" : ""}`}>
                                            {formatOI(item.call.open_interest)}
                                        </td>
                                        <td className={`py-2 px-3 text-right text-zinc-200 font-bold font-sans ${isITMCall ? "bg-indigo-950/5" : ""}`}>
                                            {formatNumber(item.call.last_price)}
                                        </td>
                                        <td className={`py-2 px-3 text-center text-zinc-500 ${isITMCall ? "bg-indigo-950/5" : ""}`}>
                                            {formatNumber(item.call.bid, 1)} / {formatNumber(item.call.ask, 1)}
                                        </td>
                                    </>
                                ) : (
                                    <td colSpan={6} className="py-2 px-3 text-center text-zinc-600 bg-zinc-900/10">No Offerings</td>
                                )}

                                {/* STRIKE LEVEL */}
                                <td className={`py-2 px-4 text-center font-bold border-x border-zinc-800 ${isATM ? "bg-zinc-800 text-indigo-400" : "bg-zinc-900/80 text-zinc-300"}`}>
                                    {formatNumber(item.strike, 0)}
                                </td>

                                {/* PUT CONTRACT */}
                                {item.put ? (
                                    <>
                                        <td className={`py-2 px-3 text-center text-zinc-500 ${isITMPut ? "bg-emerald-950/5" : ""}`}>
                                            {formatNumber(item.put.bid, 1)} / {formatNumber(item.put.ask, 1)}
                                        </td>
                                        <td className={`py-2 px-3 text-right text-zinc-200 font-bold font-sans ${isITMPut ? "bg-emerald-950/5" : ""}`}>
                                            {formatNumber(item.put.last_price)}
                                        </td>
                                        <td className={`py-2 px-3 text-right ${item.put.oi_change >= 0 ? "text-emerald-500" : "text-rose-500"} ${isITMPut ? "bg-emerald-950/5" : ""}`}>
                                            {formatOI(item.put.open_interest)}
                                        </td>
                                        <td className={`py-2 px-3 text-right text-zinc-400 ${isITMPut ? "bg-emerald-950/5" : ""}`}>
                                            {formatOI(item.put.volume)}
                                        </td>
                                        <td className={`py-2 px-3 text-right text-zinc-300 ${isITMPut ? "bg-emerald-950/5" : ""}`}>
                                            {renderGreekValue(item.put)}
                                        </td>
                                        <td className={`py-2 px-3 text-center text-emerald-400 font-sans font-medium ${isITMPut ? "bg-emerald-950/5" : ""}`}>
                                            {(item.put.implied_volatility * 100).toFixed(1)}%
                                        </td>
                                    </>
                                ) : (
                                    <td colSpan={6} className="py-2 px-3 text-center text-zinc-600 bg-zinc-900/10">No Offerings</td>
                                )}
                            </tr>
                        );
                    })}
                </tbody>
            </table>
        </div>
    );
}
