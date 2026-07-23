'use client';
import React from 'react';
import { ShieldAlert } from 'lucide-react';
import { cn } from '../../lib/utils';
import { useDashboardStore } from '../../store/dashboard-store';

const DEFAULT_RISKS = [
    { label: 'Portfolio Beta', value: '1.24', status: 'high' },
    { label: 'Max Drawdown (30d)', value: '-4.2%', status: 'medium' },
    { label: 'VaR (95%, 1d)', value: '₹2,340', status: 'low' },
    { label: 'Sharpe Ratio', value: '1.87', status: 'good' },
    { label: 'Open Position Risk', value: '18.4%', status: 'medium' },
];

const STATUS_STYLE: Record<string, string> = {
    high: 'text-rose-400 bg-rose-500/10',
    medium: 'text-amber-400 bg-amber-500/10',
    low: 'text-brand-400 bg-brand-500/10',
    good: 'text-emerald-400 bg-emerald-500/10',
};

export function RiskSummaryWidget() {
    const { data } = useDashboardStore();

    let displayList = DEFAULT_RISKS;
    if (data) {
        const ratios = data.analytics_ratios || {};
        const scores = data.scores || {};
        displayList = [
            {
                label: 'Risk Score (1-10)',
                value: String(data.risk_score ?? '3.8'),
                status: (data.risk_score ?? 0) > 6.0 ? 'high' : ((data.risk_score ?? 0) > 4.0 ? 'medium' : 'good')
            },
            {
                label: 'Max Drawdown',
                value: ratios.max_drawdown ? `${-(ratios.max_drawdown * 100).toFixed(1)}%` : '-4.2%',
                status: (ratios.max_drawdown ?? 0) > 0.08 ? 'high' : 'medium'
            },
            {
                label: 'Sharpe Ratio',
                value: String(ratios.sharpe_ratio ?? '1.87'),
                status: (ratios.sharpe_ratio ?? 0) >= 1.5 ? 'good' : 'low'
            },
            {
                label: 'Discipline Score',
                value: `${scores.trading_discipline_score ?? 100}/100`,
                status: (scores.trading_discipline_score ?? 100) >= 80 ? 'good' : 'medium'
            },
            {
                label: 'Capital Allocation',
                value: `${scores.capital_allocation_score ?? 95}/100`,
                status: (scores.capital_allocation_score ?? 95) >= 80 ? 'good' : 'medium'
            }
        ];
    }

    return (
        <div className="space-y-1.5">
            {displayList.map((r) => (
                <div key={r.label} className="flex items-center justify-between rounded-lg px-2 py-1.5 hover:bg-accent/50 transition-colors">
                    <span className="text-[11px] text-muted-foreground">{r.label}</span>
                    <span className={cn('rounded-full px-2 py-0.5 text-[11px] font-semibold', STATUS_STYLE[r.status] || 'text-brand-400 bg-brand-500/10')}>
                        {r.value}
                    </span>
                </div>
            ))}
        </div>
    );
}
