'use client';

import React, { useCallback, useEffect, useState } from 'react';
import dynamic from 'next/dynamic';
import { Plus, Save, RotateCcw, Pencil, Check } from 'lucide-react';
import { toast } from 'sonner';

import { cn } from '../../lib/utils';
import { useLayoutStore } from '../../store/layout-store';
import { useUIStore } from '../../store/ui-store';
import { WidgetShell } from '../widgets/WidgetShell';
import { MarketOverviewWidget } from '../widgets/MarketOverviewWidget';
import { WatchlistWidget } from '../widgets/WatchlistWidget';
import { NewsWidget } from '../widgets/NewsWidget';
import { AlertsWidget } from '../widgets/AlertsWidget';
import { PortfolioSummaryWidget } from '../widgets/PortfolioSummaryWidget';
import { AIInsightsWidget } from '../widgets/AIInsightsWidget';
import { RiskSummaryWidget } from '../widgets/RiskSummaryWidget';
import { RecentActivityWidget } from '../widgets/RecentActivityWidget';
import { PerformanceSummaryWidget } from '../widgets/PerformanceSummaryWidget';
import { CalendarWidget } from '../widgets/CalendarWidget';
import { WidgetLibrary } from './WidgetLibrary';
import { DashboardBuilder } from './DashboardBuilder';
import { useAuthStore } from '../../store/auth-store';
import { useDashboardStore } from '../../store/dashboard-store';
import type { WidgetType } from '../../types/widget';

// Dynamically import react-grid-layout to avoid SSR issues
const ResponsiveReactGridLayout = dynamic(
    () => import('react-grid-layout').then((mod) => {
        const { Responsive, WidthProvider } = mod as any;
        return WidthProvider(Responsive);
    }),
    { ssr: false }
);

const WIDGET_COMPONENTS: Record<WidgetType, React.ComponentType> = {
    'market-overview': MarketOverviewWidget,
    watchlist: WatchlistWidget,
    news: NewsWidget,
    alerts: AlertsWidget,
    'portfolio-summary': PortfolioSummaryWidget,
    'ai-insights': AIInsightsWidget,
    'risk-summary': RiskSummaryWidget,
    'recent-activity': RecentActivityWidget,
    'performance-summary': PerformanceSummaryWidget,
    calendar: CalendarWidget,
};

export function DashboardGrid() {
    const { layouts, widgets, setLayouts, resetLayout, saveLayout } = useLayoutStore();
    const { dashboardEditMode, toggleDashboardEditMode, setWidgetLibraryOpen } = useUIStore();

    const { user } = useAuthStore();
    const { connect, disconnect, refresh, saveLayout: apiSaveLayout } = useDashboardStore();

    const [saveName, setSaveName] = useState('');
    const [saving, setSaving] = useState(false);
    const [mounted, setMounted] = useState(false);

    useEffect(() => {
        setMounted(true);
        if (user?.id) {
            connect(user.id);
        }
        return () => {
            disconnect();
        };
    }, [user?.id, connect, disconnect]);

    const handleSave = useCallback(() => {
        const name = saveName.trim() || `Layout ${new Date().toLocaleDateString()}`;
        saveLayout(name);

        // Also save to backend
        if (user?.id) {
            apiSaveLayout(user.id, name, layouts, widgets);
        }

        setSaving(false);
        setSaveName('');
        toast.success(`Layout "${name}" saved`);
    }, [saveName, saveLayout, user?.id, layouts, widgets, apiSaveLayout]);

    const handleReset = useCallback(() => {
        resetLayout();
        toast.info('Dashboard reset to default layout');
    }, [resetLayout]);

    const rgLayouts = {
        lg: layouts,
        md: layouts.map((l) => ({ ...l, w: Math.min(l.w, 8), x: Math.min(l.x, 7) })),
        sm: layouts.map((l) => ({ ...l, w: Math.min(l.w, 6), x: Math.min(l.x, 5) })),
    };

    return (
        <div className="flex flex-col h-full">
            {/* Toolbar */}
            <div className="flex flex-shrink-0 items-center gap-2 border-b border-border bg-background/50 px-4 py-2.5 backdrop-blur-sm">
                <h1 className="text-sm font-semibold">Dashboard</h1>
                <div className="flex-1" />

                {dashboardEditMode ? (
                    <>
                        {saving ? (
                            <div className="flex items-center gap-1.5">
                                <input
                                    type="text"
                                    value={saveName}
                                    onChange={(e) => setSaveName(e.target.value)}
                                    placeholder="Layout name…"
                                    className="rounded-md border border-border bg-secondary px-2 py-1 text-xs focus:outline-none focus:ring-1 focus:ring-ring"
                                    onKeyDown={(e) => e.key === 'Enter' && handleSave()}
                                    autoFocus
                                />
                                <button
                                    onClick={handleSave}
                                    className="flex items-center gap-1 rounded-lg bg-primary px-2.5 py-1 text-xs font-semibold text-primary-foreground hover:bg-primary/95 transition-colors"
                                >
                                    <Check className="h-3 w-3" /> Save
                                </button>
                            </div>
                        ) : (
                            <button
                                onClick={() => setSaving(true)}
                                className="flex items-center gap-1.5 rounded-lg border border-border px-2.5 py-1 text-xs text-foreground hover:bg-accent transition-colors"
                            >
                                <Save className="h-3 w-3" /> Save Layout
                            </button>
                        )}
                        <button
                            onClick={handleReset}
                            className="flex items-center gap-1.5 rounded-lg border border-border px-2.5 py-1 text-xs text-foreground hover:bg-accent transition-colors"
                        >
                            <RotateCcw className="h-3 w-3" /> Reset
                        </button>
                        <button
                            onClick={() => setWidgetLibraryOpen(true)}
                            className="flex items-center gap-1.5 rounded-lg border border-border px-2.5 py-1 text-xs text-foreground hover:bg-accent transition-colors"
                        >
                            <Plus className="h-3 w-3" /> Add Widget
                        </button>
                    </>
                ) : null}

                <button
                    onClick={toggleDashboardEditMode}
                    aria-pressed={dashboardEditMode}
                    className={cn(
                        'flex items-center gap-1.5 rounded-lg px-2.5 py-1 text-xs font-medium transition-colors',
                        dashboardEditMode
                            ? 'bg-primary text-primary-foreground'
                            : 'border border-border text-foreground hover:bg-accent'
                    )}
                >
                    <Pencil className="h-3 w-3" />
                    {dashboardEditMode ? 'Done' : 'Edit'}
                </button>
            </div>

            {/* Grid */}
            <div className="flex-1 overflow-y-auto p-4">
                {mounted && ResponsiveReactGridLayout && (() => {
                    const Grid = ResponsiveReactGridLayout as any;
                    return (
                        <Grid
                            className="layout"
                            layouts={rgLayouts}
                            breakpoints={{ lg: 1200, md: 996, sm: 768, xs: 480, xxs: 0 }}
                            cols={{ lg: 12, md: 10, sm: 8, xs: 4, xxs: 2 }}
                            rowHeight={60}
                            isDraggable={dashboardEditMode}
                            isResizable={dashboardEditMode}
                            draggableHandle=".drag-handle"
                            onLayoutChange={(layout: any) => setLayouts(layout)}
                            margin={[12, 12] as [number, number]}
                            containerPadding={[0, 0] as [number, number]}
                        >
                            {widgets.map((widget) => {
                                const WidgetContent = WIDGET_COMPONENTS[widget.type];
                                return (
                                    <div key={widget.id}>
                                        <WidgetShell
                                            id={widget.id}
                                            title={widget.title}
                                            collapsed={widget.collapsed}
                                            editMode={dashboardEditMode}
                                        >
                                            {WidgetContent && <WidgetContent />}
                                        </WidgetShell>
                                    </div>
                                );
                            })}
                        </Grid>
                    );
                })()}
            </div>

            {dashboardEditMode && (
                <div className="p-4 border-t border-border bg-background/40">
                    <DashboardBuilder />
                </div>
            )}

            <WidgetLibrary />
        </div>
    );
}
