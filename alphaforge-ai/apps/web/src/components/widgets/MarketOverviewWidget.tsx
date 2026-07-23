'use client';
import React from 'react';
import { TrendingUp, TrendingDown, Minus } from 'lucide-react';

const INDICES = [
    { name: 'NIFTY 50', value: '22,456.80', change: '+124.35', pct: '+0.56%', up: true },
    { name: 'SENSEX', value: '73,849.20', change: '+387.90', pct: '+0.53%', up: true },
    { name: 'BANK NIFTY', value: '48,320.10', change: '-89.60', pct: '-0.19%', up: false },
    { name: 'NIFTY IT', value: '37,102.55', change: '+215.40', pct: '+0.58%', up: true },
];

export function MarketOverviewWidget() {
    return (
        <div className="space-y-2">
            {INDICES.map((idx) => (
                <div key={idx.name} className="flex items-center justify-between rounded-lg bg-secondary/50 px-3 py-2">
                    <span className="text-xs font-medium text-muted-foreground">{idx.name}</span>
                    <div className="flex items-center gap-3">
                        <span className="text-xs font-semibold">{idx.value}</span>
                        <span className={`flex items-center gap-0.5 text-[11px] font-medium ${idx.up ? 'text-emerald-400' : 'text-rose-400'}`}>
                            {idx.up ? <TrendingUp className="h-3 w-3" /> : <TrendingDown className="h-3 w-3" />}
                            {idx.pct}
                        </span>
                    </div>
                </div>
            ))}
            <p className="text-center text-[10px] text-muted-foreground/50 pt-1">Live feed • Placeholder data</p>
        </div>
    );
}
