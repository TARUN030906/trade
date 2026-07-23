"use client";

import React, { useState } from "react";
import { ShieldAlert, Plus, Trash2 } from "lucide-react";

interface ConstraintEditorProps {
    constraint: any;
    onUpdate: (newConstraint: any) => void;
}

export function ConstraintEditor({ constraint, onUpdate }: ConstraintEditorProps) {
    const [minW, setMinW] = useState(constraint?.min_weight ?? 0.0);
    const [maxW, setMaxW] = useState(constraint?.max_weight ?? 0.40);
    const [leverage, setLeverage] = useState(constraint?.leverage_limit ?? 1.2);
    const [turnover, setTurnover] = useState(constraint?.max_turnover ?? 0.30);
    const [txCost, setTxCost] = useState(constraint?.max_transaction_cost ?? 300.0);

    const [sectorLimits, setSectorLimits] = useState<Record<string, number>>(
        constraint?.sector_limits ?? { Technology: 0.40, "Financial Services": 0.30 }
    );

    const [newSector, setNewSector] = useState("");
    const [newLimit, setNewLimit] = useState(0.30);

    const handleUpdate = () => {
        onUpdate({
            portfolio_id: constraint?.portfolio_id ?? "5301828f-72fc-4b5b-80a5-f823a0c102a1",
            workspace_id: constraint?.workspace_id ?? "2b30193e-83b3-c392-1192-9cad0e1f2031",
            min_weight: minW,
            max_weight: maxW,
            leverage_limit: leverage,
            max_turnover: turnover,
            max_transaction_cost: txCost,
            sector_limits: sectorLimits
        });
    };

    const addSectorLimit = () => {
        if (!newSector) return;
        setSectorLimits((prev) => ({
            ...prev,
            [newSector]: newLimit
        }));
        setNewSector("");
    };

    const removeSectorLimit = (sec: string) => {
        setSectorLimits((prev) => {
            const updated = { ...prev };
            delete updated[sec];
            return updated;
        });
    };

    return (
        <div className="rounded-2xl border border-zinc-800 bg-zinc-950/20 p-6 backdrop-blur-md">
            <h3 className="text-sm font-medium text-zinc-400 uppercase tracking-wider flex items-center gap-2">
                <ShieldAlert className="h-4 w-4 text-rose-400" />
                <span>Constraint Engine Policy Editor</span>
            </h3>
            <p className="text-xs text-zinc-500 mt-1">
                Configure limits enforced in optimization runs to prevent breaches.
            </p>

            <div className="mt-6 space-y-4">
                <div className="grid grid-cols-2 gap-4">
                    <div>
                        <label className="text-[10px] text-zinc-500 uppercase font-bold tracking-wider">Min Weight Bound</label>
                        <input
                            type="number"
                            step="0.01"
                            value={minW}
                            onChange={(e) => setMinW(parseFloat(e.target.value))}
                            className="mt-1.5 w-full rounded-xl border border-zinc-800 bg-zinc-900 px-3 py-2 text-xs text-zinc-300 focus:outline-none"
                        />
                    </div>
                    <div>
                        <label className="text-[10px] text-zinc-500 uppercase font-bold tracking-wider">Max Weight Bound</label>
                        <input
                            type="number"
                            step="0.05"
                            value={maxW}
                            onChange={(e) => setMaxW(parseFloat(e.target.value))}
                            className="mt-1.5 w-full rounded-xl border border-zinc-800 bg-zinc-900 px-3 py-2 text-xs text-zinc-300 focus:outline-none"
                        />
                    </div>
                </div>

                <div className="grid grid-cols-3 gap-3">
                    <div>
                        <label className="text-[10px] text-zinc-500 uppercase font-bold tracking-wider">Leverage</label>
                        <input
                            type="number"
                            step="0.1"
                            value={leverage}
                            onChange={(e) => setLeverage(parseFloat(e.target.value))}
                            className="mt-1.5 w-full rounded-xl border border-zinc-800 bg-zinc-900 px-3 py-2 text-xs text-zinc-300 focus:outline-none"
                        />
                    </div>
                    <div>
                        <label className="text-[10px] text-zinc-500 uppercase font-bold tracking-wider">Max Turnover</label>
                        <input
                            type="number"
                            step="0.05"
                            value={turnover}
                            onChange={(e) => setTurnover(parseFloat(e.target.value))}
                            className="mt-1.5 w-full rounded-xl border border-zinc-800 bg-zinc-900 px-3 py-2 text-xs text-zinc-300 focus:outline-none"
                        />
                    </div>
                    <div>
                        <label className="text-[10px] text-zinc-500 uppercase font-bold tracking-wider">Tx Slippage Cap</label>
                        <input
                            type="number"
                            value={txCost}
                            onChange={(e) => setTxCost(parseFloat(e.target.value))}
                            className="mt-1.5 w-full rounded-xl border border-zinc-800 bg-zinc-900 px-3 py-2 text-xs text-zinc-300 focus:outline-none"
                        />
                    </div>
                </div>

                <div className="border-t border-zinc-900 pt-4">
                    <label className="text-[10px] text-zinc-550 uppercase font-bold tracking-wider">Sector Specific Allocation Caps</label>
                    <div className="mt-2 space-y-2 max-h-[140px] overflow-y-auto pr-1">
                        {Object.entries(sectorLimits).map(([sec, val]) => (
                            <div key={sec} className="flex justify-between items-center bg-zinc-900/35 border border-zinc-850 rounded-lg p-2 text-xs">
                                <span className="text-zinc-300">{sec}</span>
                                <div className="flex items-center gap-3">
                                    <span className="font-semibold text-zinc-400">{(val * 100).toFixed(0)}% Cap</span>
                                    <button
                                        onClick={() => removeSectorLimit(sec)}
                                        className="text-zinc-600 hover:text-rose-400 transition-colors"
                                    >
                                        <Trash2 className="h-3.5 w-3.5" />
                                    </button>
                                </div>
                            </div>
                        ))}
                    </div>

                    <div className="mt-3 flex gap-2">
                        <input
                            type="text"
                            placeholder="e.g. Technology"
                            value={newSector}
                            onChange={(e) => setNewSector(e.target.value)}
                            className="w-1/2 rounded-xl border border-zinc-800 bg-zinc-900 px-3 py-1.5 text-xs text-zinc-300 focus:outline-none"
                        />
                        <input
                            type="number"
                            step="0.05"
                            value={newLimit}
                            onChange={(e) => setNewLimit(parseFloat(e.target.value))}
                            className="w-1/4 rounded-xl border border-zinc-800 bg-zinc-900 px-3 py-1.5 text-xs text-zinc-300 focus:outline-none"
                        />
                        <button
                            onClick={addSectorLimit}
                            type="button"
                            className="w-1/4 flex items-center justify-center gap-1 rounded-xl bg-zinc-800 hover:bg-zinc-700 text-zinc-200 text-xs font-semibold"
                        >
                            <Plus className="h-3.5 w-3.5" />
                            <span>Add</span>
                        </button>
                    </div>
                </div>

                <button
                    onClick={handleUpdate}
                    className="w-full mt-4 rounded-xl bg-zinc-100 hover:bg-zinc-200 active:bg-zinc-300 text-zinc-950 font-bold py-2.5 text-xs transition-all"
                >
                    Save Constraint Limits Policy
                </button>
            </div>
        </div>
    );
}
