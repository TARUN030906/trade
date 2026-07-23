'use client';

import React from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { X, Plus } from 'lucide-react';
import { cn } from '../../lib/utils';
import { useUIStore } from '../../store/ui-store';
import { useLayoutStore } from '../../store/layout-store';
import type { WidgetType } from '../../types/widget';

const WIDGET_DEFINITIONS: Array<{ type: WidgetType; label: string; description: string; icon: string }> = [
    { type: 'market-overview', label: 'Market Overview', description: 'Live index prices and changes', icon: '📈' },
    { type: 'watchlist', label: 'Watchlist', description: 'Track your favourite symbols', icon: '👁️' },
    { type: 'news', label: 'News', description: 'Latest financial headlines', icon: '📰' },
    { type: 'alerts', label: 'Alerts', description: 'Your active price alerts', icon: '🔔' },
    { type: 'portfolio-summary', label: 'Portfolio Summary', description: 'Holdings and daily P&L', icon: '💼' },
    { type: 'ai-insights', label: 'AI Insights', description: 'AI-generated market observations', icon: '🤖' },
    { type: 'risk-summary', label: 'Risk Summary', description: 'Portfolio risk metrics', icon: '🛡️' },
    { type: 'recent-activity', label: 'Recent Activity', description: 'Trades, alerts and events feed', icon: '⚡' },
    { type: 'performance-summary', label: 'Performance Summary', description: 'Historical returns and metrics', icon: '🏆' },
    { type: 'calendar', label: 'Calendar', description: 'Upcoming market events', icon: '📅' },
];

export function WidgetLibrary() {
    const { widgetLibraryOpen, setWidgetLibraryOpen } = useUIStore();
    const { addWidget } = useLayoutStore();

    function handleAdd(type: WidgetType) {
        addWidget(type);
        setWidgetLibraryOpen(false);
    }

    return (
        <AnimatePresence>
            {widgetLibraryOpen && (
                <>
                    <motion.div
                        initial={{ opacity: 0 }}
                        animate={{ opacity: 1 }}
                        exit={{ opacity: 0 }}
                        className="fixed inset-0 z-50 bg-black/60 backdrop-blur-sm"
                        onClick={() => setWidgetLibraryOpen(false)}
                        aria-hidden="true"
                    />
                    <motion.div
                        role="dialog"
                        aria-modal="true"
                        aria-label="Widget library"
                        initial={{ opacity: 0, y: 20, scale: 0.97 }}
                        animate={{ opacity: 1, y: 0, scale: 1 }}
                        exit={{ opacity: 0, y: 20, scale: 0.97 }}
                        transition={{ type: 'spring', stiffness: 400, damping: 35 }}
                        className="fixed left-1/2 top-1/2 z-50 w-full max-w-[560px] -translate-x-1/2 -translate-y-1/2 rounded-2xl border border-border bg-popover shadow-2xl"
                    >
                        <div className="flex items-center justify-between border-b border-border px-5 py-3.5">
                            <h2 className="font-semibold">Widget Library</h2>
                            <button
                                onClick={() => setWidgetLibraryOpen(false)}
                                aria-label="Close widget library"
                                className="flex h-7 w-7 items-center justify-center rounded-md text-muted-foreground hover:bg-accent hover:text-foreground transition-colors"
                            >
                                <X className="h-4 w-4" />
                            </button>
                        </div>

                        <div className="grid grid-cols-2 gap-2 p-4 max-h-[480px] overflow-y-auto">
                            {WIDGET_DEFINITIONS.map((def) => (
                                <button
                                    key={def.type}
                                    onClick={() => handleAdd(def.type)}
                                    className={cn(
                                        'flex items-start gap-3 rounded-xl border border-border p-3 text-left',
                                        'hover:border-primary/50 hover:bg-primary/5 transition-all group'
                                    )}
                                >
                                    <span className="text-xl flex-shrink-0">{def.icon}</span>
                                    <div className="flex-1 min-w-0">
                                        <p className="text-sm font-medium group-hover:text-primary transition-colors">{def.label}</p>
                                        <p className="text-[11px] text-muted-foreground mt-0.5 leading-snug">{def.description}</p>
                                    </div>
                                    <Plus className="h-3.5 w-3.5 flex-shrink-0 text-muted-foreground opacity-0 group-hover:opacity-100 transition-opacity mt-0.5" />
                                </button>
                            ))}
                        </div>
                    </motion.div>
                </>
            )}
        </AnimatePresence>
    );
}
