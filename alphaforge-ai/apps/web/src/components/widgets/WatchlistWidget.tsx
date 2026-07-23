'use client';
import React from 'react';
import { TrendingUp, TrendingDown } from 'lucide-react';

const STOCKS = [
    { symbol: 'RELIANCE', ltp: '2,854.50', change: '+1.2%', up: true },
    { symbol: 'TCS', ltp: '3,912.00', change: '+0.8%', up: true },
    { symbol: 'INFY', ltp: '1,567.30', change: '-0.4%', up: false },
    { symbol: 'HDFC', ltp: '1,723.80', change: '+2.1%', up: true },
    { symbol: 'ICICI', ltp: '972.15', change: '-0.7%', up: false },
];

export function WatchlistWidget() {
    return (
        <div className="space-y-1.5">
            <div className="grid grid-cols-3 gap-2 px-1 text-[10px] font-medium uppercase tracking-wider text-muted-foreground/60">
                <span>Symbol</span>
                <span className="text-right">LTP</span>
                <span className="text-right">Chg%</span>
            </div>
            {STOCKS.map((s) => (
                <div key={s.symbol} className="grid grid-cols-3 items-center gap-2 rounded-md px-1 py-1.5 hover:bg-accent/50 transition-colors cursor-pointer">
                    <span className="text-xs font-semibold">{s.symbol}</span>
                    <span className="text-right text-xs">{s.ltp}</span>
                    <span className={`flex items-center justify-end gap-0.5 text-xs font-medium ${s.up ? 'text-emerald-400' : 'text-rose-400'}`}>
                        {s.up ? <TrendingUp className="h-3 w-3" /> : <TrendingDown className="h-3 w-3" />}
                        {s.change}
                    </span>
                </div>
            ))}
        </div>
    );
}
