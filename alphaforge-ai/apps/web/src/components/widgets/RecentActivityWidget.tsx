'use client';
import React from 'react';
import { ArrowRightLeft, Book, Bell, FlaskConical } from 'lucide-react';
import { formatRelativeTime } from '../../lib/utils';

const ACTIVITIES = [
    { icon: ArrowRightLeft, label: 'BUY 10 RELIANCE @ ₹2,854', time: new Date(Date.now() - 1000 * 60 * 8), type: 'trade' },
    { icon: FlaskConical, label: 'Backtest "MACD Cross" complete', time: new Date(Date.now() - 1000 * 60 * 25), type: 'system' },
    { icon: Bell, label: 'Alert fired: NIFTY > 22,500', time: new Date(Date.now() - 1000 * 60 * 42), type: 'alert' },
    { icon: Book, label: 'Watchlist "Top Picks" updated', time: new Date(Date.now() - 1000 * 60 * 90), type: 'watchlist' },
];

const TYPE_COLOR: Record<string, string> = {
    trade: 'text-emerald-400', system: 'text-brand-400', alert: 'text-rose-400', watchlist: 'text-amber-400',
};

export function RecentActivityWidget() {
    return (
        <div className="space-y-1.5">
            {ACTIVITIES.map((a, i) => (
                <div key={i} className="flex items-start gap-2.5 rounded-lg px-1 py-1.5 hover:bg-accent/50 transition-colors">
                    <a.icon className={`mt-0.5 h-3.5 w-3.5 flex-shrink-0 ${TYPE_COLOR[a.type]}`} />
                    <div className="flex-1 min-w-0">
                        <p className="text-[11px] leading-snug text-foreground">{a.label}</p>
                        <p className="text-[10px] text-muted-foreground">{formatRelativeTime(a.time)}</p>
                    </div>
                </div>
            ))}
        </div>
    );
}
