'use client';
import React from 'react';
import { Bell } from 'lucide-react';
import { cn } from '../../lib/utils';
import { useDashboardStore } from '../../store/dashboard-store';

const DEFAULT_ALERTS = [
    { label: 'NIFTY above 22,500', type: 'price', active: true, color: 'text-emerald-400' },
    { label: 'INFY volume spike alert', type: 'volume', active: true, color: 'text-amber-400' },
    { label: 'Portfolio loss > 2%', type: 'risk', active: false, color: 'text-rose-400' },
    { label: 'Backtest email on finish', type: 'system', active: true, color: 'text-brand-400' },
];

export function AlertsWidget() {
    const { data } = useDashboardStore();

    // Grouped alerts from websocket
    const grouped = data?.alerts?.grouped_alerts;

    let displayList = DEFAULT_ALERTS;
    if (grouped) {
        displayList = [];
        const criticals = grouped.CRITICAL || [];
        const highs = grouped.HIGH || [];
        const mediums = grouped.MEDIUM || [];
        const infos = grouped.INFO || [];

        const all = [...criticals, ...highs, ...mediums, ...infos];
        displayList = all.map((alt: any) => ({
            label: alt.message,
            type: alt.type?.toLowerCase() || 'system',
            active: true,
            color: alt.priority === 'CRITICAL' ? 'text-rose-400' : (alt.priority === 'HIGH' ? 'text-amber-500' : 'text-emerald-400')
        }));
    }

    return (
        <div className="space-y-2">
            {displayList.map((a, i) => (
                <div key={i} className="flex items-center gap-2.5 rounded-lg px-2 py-1.5 hover:bg-accent/50 transition-colors">
                    <Bell className={cn('h-3.5 w-3.5 flex-shrink-0', a.color)} />
                    <span className={cn('flex-1 text-[11px]', a.active ? 'text-foreground' : 'text-muted-foreground line-through')}>{a.label}</span>
                    <span className={cn('text-[9px] font-semibold uppercase rounded-full px-1.5 py-0.5',
                        a.active ? 'bg-emerald-500/15 text-emerald-400' : 'bg-muted text-muted-foreground'
                    )}>
                        {a.active ? 'ON' : 'OFF'}
                    </span>
                </div>
            ))}
        </div>
    );
}
