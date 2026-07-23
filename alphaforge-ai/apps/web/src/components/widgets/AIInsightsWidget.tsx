'use client';
import React from 'react';
import { Bot, Sparkles } from 'lucide-react';
import { useDashboardStore } from '../../store/dashboard-store';

const DEFAULT_INSIGHTS = [
    { label: 'NIFTY approaching overbought RSI zone (72). Watch for reversal.', priority: 'high' },
    { label: 'Unusual options activity detected in BANKNIFTY — bullish skew building.', priority: 'medium' },
    { label: 'Sector rotation: IT outperforming Metals post-budget expectations.', priority: 'low' },
];

const PRIORITY_COLORS: Record<string, string> = {
    high: 'border-l-rose-500',
    medium: 'border-l-amber-500',
    low: 'border-l-brand-500',
};

export function AIInsightsWidget() {
    const { data } = useDashboardStore();

    // AI insights from websocket snapshot
    const insights = data?.generated_insights?.data ?? [];

    // Fallback if no active insights
    const displayList = insights.length > 0 ? insights.map((ins: any) => ({
        label: ins.message,
        priority: ins.type === 'RISK' ? 'high' : (ins.type === 'PORTFOLIO' ? 'medium' : 'low')
    })) : DEFAULT_INSIGHTS;

    return (
        <div className="space-y-2">
            <div className="flex items-center gap-1.5 mb-1 justify-between">
                <div className="flex items-center gap-1.5">
                    <Sparkles className="h-3.5 w-3.5 text-violet-400" />
                    <span className="text-[10px] font-semibold uppercase tracking-widest text-violet-400">
                        {data ? 'AI Live Diagnostics' : 'AI Generated • Placeholder'}
                    </span>
                </div>
                {data?.ai_confidence_score && (
                    <span className="text-[10px] bg-violet-500/10 text-violet-400 px-1.5 py-0.5 rounded font-mono">
                        Conf: {data.ai_confidence_score}%
                    </span>
                )}
            </div>
            {displayList.map((insight: any, i: number) => (
                <div key={i} className={`border-l-2 pl-2.5 py-1 rounded-r-md bg-violet-500/5 ${PRIORITY_COLORS[insight.priority] || 'border-l-violet-500'}`}>
                    <p className="text-[11px] leading-snug text-foreground">{insight.label}</p>
                </div>
            ))}
        </div>
    );
}
