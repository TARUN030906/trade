'use client';
import React from 'react';

const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const PERF = [4.2, -1.8, 6.1, 2.3, -0.9, 7.5, 3.8, -2.1, 5.4, 1.2, 8.1, 3.6];

export function PerformanceSummaryWidget() {
    const max = Math.max(...PERF.map(Math.abs));
    return (
        <div className="space-y-3">
            <div className="grid grid-cols-3 gap-2">
                <div className="rounded-lg bg-secondary p-2">
                    <p className="text-[9px] uppercase tracking-wider text-muted-foreground">YTD Return</p>
                    <p className="text-sm font-bold text-emerald-400">+38.5%</p>
                </div>
                <div className="rounded-lg bg-secondary p-2">
                    <p className="text-[9px] uppercase tracking-wider text-muted-foreground">Sharpe</p>
                    <p className="text-sm font-bold">1.87</p>
                </div>
                <div className="rounded-lg bg-secondary p-2">
                    <p className="text-[9px] uppercase tracking-wider text-muted-foreground">Win Rate</p>
                    <p className="text-sm font-bold">68%</p>
                </div>
            </div>
            {/* Mini bar chart */}
            <div className="flex items-end gap-0.5 h-16">
                {PERF.map((val, i) => (
                    <div key={i} className="flex flex-col items-center gap-0.5 flex-1">
                        <div
                            className={`w-full rounded-t ${val >= 0 ? 'bg-emerald-500/70' : 'bg-rose-500/70'}`}
                            style={{ height: `${(Math.abs(val) / max) * 100}%` }}
                        />
                        <span className="text-[8px] text-muted-foreground">{MONTHS[i].slice(0, 1)}</span>
                    </div>
                ))}
            </div>
        </div>
    );
}
