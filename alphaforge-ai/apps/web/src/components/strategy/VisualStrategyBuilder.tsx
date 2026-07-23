"use client";

import React, { useState } from "react";
import { StrategyDefinition, IndicatorConfig, ConditionOperator, RuleConfig, PositionSizingType } from "../../types/strategy";

interface VisualStrategyBuilderProps {
    onSave: (strat: StrategyDefinition) => void;
    isSaving: boolean;
}

export const VisualStrategyBuilder: React.FC<VisualStrategyBuilderProps> = ({ onSave, isSaving }) => {
    const [name, setName] = useState("Alpha Momentum");
    const [description, setDescription] = useState("Declarative dual-EMA crossover with ATR risk sizing.");
    const [instruments, setInstruments] = useState("AAPL,TSLA");
    const [timeframes, setTimeframes] = useState("5m,1h");

    // Indicators list
    const [indicators, setIndicators] = useState<IndicatorConfig[]>([
        { name: "ema_fast", type: "EMA", timeframe: "5m", parameters: { period: 12 } },
        { name: "ema_slow", type: "EMA", timeframe: "5m", parameters: { period: 26 } },
        { name: "atr_indicator", type: "ATR", timeframe: "5m", parameters: { period: 14 } }
    ]);

    // Entry Rules
    const [entryRules, setEntryRules] = useState<RuleConfig[]>([
        {
            logic_gate: "AND",
            conditions: [
                { indicator_a: "ema_fast", operator: "CROSSOVER", indicator_b: "ema_slow" }
            ]
        }
    ]);

    // Exit Rules
    const [stopLossPct, setStopLossPct] = useState(0.02);
    const [targetPct, setTargetPct] = useState(0.05);
    const [trailingStopPct, setTrailingStopPct] = useState(0.015);

    // Position Sizing
    const [sizingType, setSizingType] = useState<PositionSizingType>("VOLATILITY");
    const [sizingValue, setSizingValue] = useState(1.0);
    const [maxExposure, setMaxExposure] = useState(0.30);
    const [maxPositions, setMaxPositions] = useState(5);

    // Risk Rules
    const [maxDailyLoss, setMaxDailyLoss] = useState(0.05);
    const [maxDrawdown, setMaxDrawdown] = useState(0.15);

    const getStrategyDefinition = (): StrategyDefinition => {
        return {
            id: name.toLowerCase().replace(/\s+/g, "-"),
            name,
            description,
            version: "1.0.0",
            instruments: instruments.split(",").map(i => i.trim()).filter(Boolean),
            timeframes: timeframes.split(",").map(t => t.trim()).filter(Boolean),
            indicators,
            entry_rules: { rules: entryRules },
            exit_rules: {
                target_pct: targetPct || undefined,
                stop_loss_pct: stopLossPct || undefined,
                trailing_pct: trailingStopPct || undefined
            },
            position_sizing: {
                type: sizingType,
                value: sizingValue,
                max_exposure_pct: maxExposure,
                max_open_positions: maxPositions
            },
            risk_rules: {
                max_daily_loss_pct: maxDailyLoss,
                max_drawdown_pct: maxDrawdown,
                asset_limits: {},
                sector_limits: {}
            },
            parameters: {
                ema_fast_period: 12,
                ema_slow_period: 26
            },
            metadata: {},
            validation_status: "PENDING"
        };
    };

    const handleAddIndicator = () => {
        setIndicators([
            ...indicators,
            { name: `indicator_${indicators.length + 1}`, type: "SMA", timeframe: "5m", parameters: { period: 14 } }
        ]);
    };

    const handleRemoveIndicator = (idx: number) => {
        setIndicators(indicators.filter((_, i) => i !== idx));
    };

    const handleUpdateIndicator = (idx: number, field: keyof IndicatorConfig, value: any) => {
        const updated = [...indicators];
        if (field === "parameters") {
            updated[idx] = { ...updated[idx], parameters: value };
        } else {
            updated[idx] = { ...updated[idx], [field]: value } as any;
        }
        setIndicators(updated);
    };

    const handleAddCondition = (ruleIdx: number) => {
        const updated = [...entryRules];
        updated[ruleIdx].conditions.push({ indicator_a: "close", operator: "GT", constant_b: 100 });
        setEntryRules(updated);
    };

    const handleUpdateCondition = (ruleIdx: number, condIdx: number, field: string, val: any) => {
        const updated = [...entryRules];
        const cond = updated[ruleIdx].conditions[condIdx];
        if (field === "operator") {
            cond.operator = val as ConditionOperator;
        } else if (field === "constant_b") {
            cond.constant_b = val ? Number(val) : undefined;
            if (val) cond.indicator_b = undefined;
        } else {
            (cond as any)[field] = val;
            if (field === "indicator_b") cond.constant_b = undefined;
        }
        setEntryRules(updated);
    };

    return (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Configuration Area */}
            <div className="lg:col-span-2 space-y-6">
                {/* Basic Settings */}
                <section className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 backdrop-blur-md">
                    <h2 className="text-lg font-bold text-white mb-4">Initial Configuration</h2>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        <div>
                            <label className="block text-xs font-semibold text-slate-400 uppercase mb-1">Strategy Name</label>
                            <input
                                type="text"
                                value={name}
                                onChange={(e) => setName(e.target.value)}
                                className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-violet-500"
                            />
                        </div>
                        <div>
                            <label className="block text-xs font-semibold text-slate-400 uppercase mb-1">Instruments (comma-separated)</label>
                            <input
                                type="text"
                                value={instruments}
                                onChange={(e) => setInstruments(e.target.value)}
                                className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-violet-500"
                            />
                        </div>
                        <div className="md:col-span-2">
                            <label className="block text-xs font-semibold text-slate-400 uppercase mb-1">Description</label>
                            <textarea
                                value={description}
                                onChange={(e) => setDescription(e.target.value)}
                                className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-violet-500 h-16 resize-none"
                            />
                        </div>
                        <div>
                            <label className="block text-xs font-semibold text-slate-400 uppercase mb-1">Primary Timeframes</label>
                            <input
                                type="text"
                                value={timeframes}
                                onChange={(e) => setTimeframes(e.target.value)}
                                className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-violet-500"
                            />
                        </div>
                    </div>
                </section>

                {/* Technical Indicators */}
                <section className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 backdrop-blur-md">
                    <div className="flex justify-between items-center mb-4">
                        <h2 className="text-lg font-bold text-white">Declarative Indicators</h2>
                        <button
                            onClick={handleAddIndicator}
                            className="bg-violet-650 hover:bg-violet-700 text-white font-bold py-1 px-3 rounded text-xs transition duration-150"
                        >
                            + Add Indicator
                        </button>
                    </div>
                    <div className="space-y-3">
                        {indicators.map((ind, idx) => (
                            <div key={idx} className="flex flex-col md:flex-row md:items-center gap-3 bg-slate-950/60 border border-slate-800/80 p-3 rounded-lg">
                                <input
                                    type="text"
                                    value={ind.name}
                                    onChange={(e) => handleUpdateIndicator(idx, "name", e.target.value)}
                                    placeholder="Indicator Output Name"
                                    className="bg-slate-900 border border-slate-800 rounded px-2 py-1 text-xs text-white"
                                />
                                <select
                                    value={ind.type}
                                    onChange={(e) => handleUpdateIndicator(idx, "type", e.target.value)}
                                    className="bg-slate-900 border border-slate-800 rounded px-2 py-1 text-xs text-white"
                                >
                                    <option value="SMA">SMA</option>
                                    <option value="EMA">EMA</option>
                                    <option value="RSI">RSI</option>
                                    <option value="MACD">MACD</option>
                                    <option value="ATR">ATR</option>
                                    <option value="REGIME">Regime Filter</option>
                                    <option value="GREEKS">Options Greeks</option>
                                </select>
                                <input
                                    type="text"
                                    value={ind.timeframe}
                                    onChange={(e) => handleUpdateIndicator(idx, "timeframe", e.target.value)}
                                    placeholder="5m"
                                    className="w-16 bg-slate-900 border border-slate-800 rounded px-2 py-1 text-xs text-white text-center"
                                />
                                <div className="flex items-center gap-2">
                                    <span className="text-[10px] text-slate-400 uppercase">Period/Arg:</span>
                                    <input
                                        type="number"
                                        value={ind.parameters.period || ind.parameters.fast_period || 14}
                                        onChange={(e) => handleUpdateIndicator(idx, "parameters", { ...ind.parameters, period: Number(e.target.value) })}
                                        className="w-16 bg-slate-900 border border-slate-800 rounded px-2 py-1 text-xs text-white text-center"
                                    />
                                </div>
                                <button
                                    onClick={() => handleRemoveIndicator(idx)}
                                    className="md:ml-auto text-red-500 hover:text-red-400 text-xs"
                                >
                                    Delete
                                </button>
                            </div>
                        ))}
                    </div>
                </section>

                {/* Rule Editor (Entry Signals) */}
                <section className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 backdrop-blur-md">
                    <h2 className="text-lg font-bold text-white mb-4">Signal Rules (Entry Trigger)</h2>
                    {entryRules.map((rule, rIdx) => (
                        <div key={rIdx} className="bg-slate-950/60 border border-slate-800/80 rounded-lg p-4 space-y-3">
                            <div className="flex justify-between items-center">
                                <span className="text-xs font-semibold text-violet-400">Logic gate: {rule.logic_gate}</span>
                                <button
                                    onClick={() => handleAddCondition(rIdx)}
                                    className="text-violet-400 hover:text-white text-xs font-semibold"
                                >
                                    + Add Condition
                                </button>
                            </div>
                            <div className="space-y-2">
                                {rule.conditions.map((cond, cIdx) => (
                                    <div key={cIdx} className="grid grid-cols-1 md:grid-cols-4 gap-2 items-center text-xs">
                                        <input
                                            type="text"
                                            value={cond.indicator_a}
                                            onChange={(e) => handleUpdateCondition(rIdx, cIdx, "indicator_a", e.target.value)}
                                            placeholder="e.g. close"
                                            className="bg-slate-900 border border-slate-800 rounded px-2 py-1 text-white"
                                        />
                                        <select
                                            value={cond.operator}
                                            onChange={(e) => handleUpdateCondition(rIdx, cIdx, "operator", e.target.value)}
                                            className="bg-slate-900 border border-slate-800 rounded px-2 py-1 text-white"
                                        >
                                            <option value="CROSSOVER">CROSSOVER</option>
                                            <option value="CROSSUNDER">CROSSUNDER</option>
                                            <option value="GT">Greater Than (&gt;)</option>
                                            <option value="GTE">GTE (&gt;=)</option>
                                            <option value="LT">Less Than (&lt;)</option>
                                            <option value="LTE">LTE (&lt;=)</option>
                                            <option value="EQ">Equals (==)</option>
                                        </select>
                                        {cond.indicator_b !== undefined || cond.constant_b === undefined ? (
                                            <input
                                                type="text"
                                                value={cond.indicator_b || ""}
                                                onChange={(e) => handleUpdateCondition(rIdx, cIdx, "indicator_b", e.target.value)}
                                                placeholder="Compared Indicator"
                                                className="bg-slate-900 border border-slate-800 rounded px-2 py-1 text-white"
                                            />
                                        ) : (
                                            <input
                                                type="number"
                                                value={cond.constant_b}
                                                onChange={(e) => handleUpdateCondition(rIdx, cIdx, "constant_b", e.target.value)}
                                                placeholder="Constant Value"
                                                className="bg-slate-900 border border-slate-800 rounded px-2 py-1 text-white"
                                            />
                                        )}
                                        <button
                                            onClick={() => {
                                                const updated = [...entryRules];
                                                updated[rIdx].conditions = updated[rIdx].conditions.filter((_, i) => i !== cIdx);
                                                setEntryRules(updated);
                                            }}
                                            className="text-red-500 hover:text-red-400 text-left md:text-center text-[11px]"
                                        >
                                            Delete
                                        </button>
                                    </div>
                                ))}
                            </div>
                        </div>
                    ))}
                </section>
            </div>

            {/* Sizing, Risk, & Definition Export */}
            <div className="space-y-6">
                {/* Trade Sizing & Risk Controls */}
                <section className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 backdrop-blur-md">
                    <h2 className="text-lg font-bold text-white mb-4">Sizing & Risk Management</h2>
                    <div className="space-y-4">
                        <div>
                            <label className="block text-xs font-semibold text-slate-400 uppercase mb-1">Position Sizer</label>
                            <select
                                value={sizingType}
                                onChange={(e) => setSizingType(e.target.value as PositionSizingType)}
                                className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-sm text-white focus:outline-none"
                            >
                                <option value="FIXED_QUANTITY">Fixed Shares Size</option>
                                <option value="FIXED_CAPITAL">Fixed Capital Sizing</option>
                                <option value="RISK_PERCENT">Capital Risk % sizing</option>
                                <option value="VOLATILITY">Volatility (ATR units)</option>
                            </select>
                        </div>
                        <div>
                            <label className="block text-xs font-semibold text-slate-400 uppercase mb-1">Sizer Value</label>
                            <input
                                type="number"
                                value={sizingValue}
                                onChange={(e) => setSizingValue(Number(e.target.value))}
                                className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-sm text-white focus:outline-none"
                            />
                        </div>
                        <div className="grid grid-cols-2 gap-4">
                            <div>
                                <label className="block text-xs font-semibold text-slate-400 uppercase mb-1">Max Capital Exposure %</label>
                                <input
                                    type="number"
                                    step="0.05"
                                    value={maxExposure}
                                    onChange={(e) => setMaxExposure(Number(e.target.value))}
                                    className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-sm text-white focus:outline-none"
                                />
                            </div>
                            <div>
                                <label className="block text-xs font-semibold text-slate-400 uppercase mb-1">Max Open Positions</label>
                                <input
                                    type="number"
                                    value={maxPositions}
                                    onChange={(e) => setMaxPositions(Number(e.target.value))}
                                    className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-sm text-white focus:outline-none"
                                />
                            </div>
                        </div>

                        <hr className="border-slate-800/80 my-4" />

                        <div className="grid grid-cols-2 gap-4">
                            <div>
                                <label className="block text-xs font-semibold text-slate-400 uppercase mb-1">Stop Loss Pct</label>
                                <input
                                    type="number"
                                    step="0.005"
                                    value={stopLossPct}
                                    onChange={(e) => setStopLossPct(Number(e.target.value))}
                                    className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-sm text-white focus:outline-none"
                                />
                            </div>
                            <div>
                                <label className="block text-xs font-semibold text-slate-400 uppercase mb-1">Profit Target Pct</label>
                                <input
                                    type="number"
                                    step="0.01"
                                    value={targetPct}
                                    onChange={(e) => setTargetPct(Number(e.target.value))}
                                    className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-sm text-white focus:outline-none"
                                />
                            </div>
                        </div>

                        <div className="grid grid-cols-2 gap-4">
                            <div>
                                <label className="block text-xs font-semibold text-slate-400 uppercase mb-1">Max Daily Loss Pct</label>
                                <input
                                    type="number"
                                    step="0.01"
                                    value={maxDailyLoss}
                                    onChange={(e) => setMaxDailyLoss(Number(e.target.value))}
                                    className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-sm text-white focus:outline-none"
                                />
                            </div>
                            <div>
                                <label className="block text-xs font-semibold text-slate-400 uppercase mb-1">Max Drawdown Pct</label>
                                <input
                                    type="number"
                                    step="0.01"
                                    value={maxDrawdown}
                                    onChange={(e) => setMaxDrawdown(Number(e.target.value))}
                                    className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-sm text-white focus:outline-none"
                                />
                            </div>
                        </div>
                    </div>
                </section>

                {/* JSON Preview & Save Actions */}
                <section className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 backdrop-blur-md">
                    <h2 className="text-lg font-bold text-white mb-2">Compiled Strategy JSON</h2>
                    <pre className="w-full bg-slate-950/80 border border-slate-800/80 rounded-lg p-3 text-[10px] text-violet-300 font-mono h-40 overflow-y-auto mb-4">
                        {JSON.stringify(getStrategyDefinition(), null, 2)}
                    </pre>
                    <button
                        onClick={() => onSave(getStrategyDefinition())}
                        disabled={isSaving}
                        className="w-full bg-gradient-to-r from-violet-650 to-indigo-650 hover:from-violet-700 hover:to-indigo-700 text-white font-bold py-2.5 px-4 rounded-lg opacity-90 hover:opacity-100 transition duration-150 text-sm disabled:opacity-50"
                    >
                        {isSaving ? "Compiling..." : "Save & Compile Strategy"}
                    </button>
                </section>
            </div>
        </div>
    );
};
