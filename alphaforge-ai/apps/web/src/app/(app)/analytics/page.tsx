import React from 'react';
import PerformanceDashboard from '@/components/analytics/PerformanceDashboard';

export const metadata = {
    title: 'Performance & Attribution Analytics - AlphaForge AI',
    description: 'Track time-weighted and money-weighted investment returns, Brinson sector attribution effects, factor regressions, and slippage.',
};

export default function AnalyticsPage() {
    return <PerformanceDashboard />;
}
