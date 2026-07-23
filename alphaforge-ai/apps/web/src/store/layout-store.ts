import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import type { WidgetConfig, WidgetLayout } from '../types/widget';
import { nanoid } from '../lib/utils';

interface LayoutState {
    layouts: WidgetLayout[];
    widgets: WidgetConfig[];
    savedLayouts: Array<{ id: string; name: string; layouts: WidgetLayout[]; widgets: WidgetConfig[] }>;

    // Actions
    setLayouts: (layouts: WidgetLayout[]) => void;
    addWidget: (type: import('../types/widget').WidgetType) => void;
    removeWidget: (id: string) => void;
    toggleWidgetCollapsed: (id: string) => void;
    saveLayout: (name: string) => void;
    loadLayout: (id: string) => void;
    resetLayout: () => void;
}

const DEFAULT_WIDGETS: WidgetConfig[] = [
    { id: 'w1', type: 'market-overview', title: 'Market Overview', collapsed: false },
    { id: 'w2', type: 'watchlist', title: 'Watchlist', collapsed: false },
    { id: 'w3', type: 'portfolio-summary', title: 'Portfolio Summary', collapsed: false },
    { id: 'w4', type: 'news', title: 'News', collapsed: false },
    { id: 'w5', type: 'alerts', title: 'Alerts', collapsed: false },
    { id: 'w6', type: 'ai-insights', title: 'AI Insights', collapsed: false },
    { id: 'w7', type: 'risk-summary', title: 'Risk Summary', collapsed: false },
    { id: 'w8', type: 'recent-activity', title: 'Recent Activity', collapsed: false },
    { id: 'w9', type: 'performance-summary', title: 'Performance Summary', collapsed: false },
    { id: 'w10', type: 'calendar', title: 'Calendar', collapsed: false },
];

const DEFAULT_LAYOUTS: WidgetLayout[] = [
    { i: 'w1', x: 0, y: 0, w: 6, h: 4, minW: 3, minH: 3 },
    { i: 'w2', x: 6, y: 0, w: 6, h: 4, minW: 3, minH: 3 },
    { i: 'w3', x: 0, y: 4, w: 4, h: 3, minW: 2, minH: 2 },
    { i: 'w4', x: 4, y: 4, w: 4, h: 3, minW: 2, minH: 2 },
    { i: 'w5', x: 8, y: 4, w: 4, h: 3, minW: 2, minH: 2 },
    { i: 'w6', x: 0, y: 7, w: 4, h: 3, minW: 2, minH: 2 },
    { i: 'w7', x: 4, y: 7, w: 4, h: 3, minW: 2, minH: 2 },
    { i: 'w8', x: 8, y: 7, w: 4, h: 3, minW: 2, minH: 2 },
    { i: 'w9', x: 0, y: 10, w: 6, h: 3, minW: 3, minH: 2 },
    { i: 'w10', x: 6, y: 10, w: 6, h: 3, minW: 3, minH: 2 },
];

const WIDGET_DEFAULTS: Record<import('../types/widget').WidgetType, { w: number; h: number }> = {
    'market-overview': { w: 6, h: 4 },
    watchlist: { w: 4, h: 4 },
    news: { w: 4, h: 3 },
    alerts: { w: 4, h: 3 },
    'portfolio-summary': { w: 4, h: 3 },
    'ai-insights': { w: 4, h: 3 },
    'risk-summary': { w: 4, h: 3 },
    'recent-activity': { w: 4, h: 3 },
    'performance-summary': { w: 6, h: 3 },
    calendar: { w: 6, h: 3 },
};

export const useLayoutStore = create<LayoutState>()(
    persist(
        (set, get) => ({
            layouts: DEFAULT_LAYOUTS,
            widgets: DEFAULT_WIDGETS,
            savedLayouts: [],

            setLayouts: (layouts) => set({ layouts }),

            addWidget: (type) => {
                const id = nanoid();
                const labelMap: Record<import('../types/widget').WidgetType, string> = {
                    'market-overview': 'Market Overview',
                    watchlist: 'Watchlist',
                    news: 'News',
                    alerts: 'Alerts',
                    'portfolio-summary': 'Portfolio Summary',
                    'ai-insights': 'AI Insights',
                    'risk-summary': 'Risk Summary',
                    'recent-activity': 'Recent Activity',
                    'performance-summary': 'Performance Summary',
                    calendar: 'Calendar',
                };
                const def = WIDGET_DEFAULTS[type] ?? { w: 4, h: 3 };
                const maxY = get().layouts.reduce((m, l) => Math.max(m, l.y + l.h), 0);
                set((s) => ({
                    widgets: [...s.widgets, { id, type, title: labelMap[type], collapsed: false }],
                    layouts: [...s.layouts, { i: id, x: 0, y: maxY, w: def.w, h: def.h, minW: 2, minH: 2 }],
                }));
            },

            removeWidget: (id) =>
                set((s) => ({
                    widgets: s.widgets.filter((w) => w.id !== id),
                    layouts: s.layouts.filter((l) => l.i !== id),
                })),

            toggleWidgetCollapsed: (id) =>
                set((s) => ({
                    widgets: s.widgets.map((w) =>
                        w.id === id ? { ...w, collapsed: !w.collapsed } : w
                    ),
                })),

            saveLayout: (name) => {
                const { layouts, widgets } = get();
                set((s) => ({
                    savedLayouts: [
                        {
                            id: nanoid(),
                            name,
                            layouts: JSON.parse(JSON.stringify(layouts)),
                            widgets: JSON.parse(JSON.stringify(widgets)),
                        },
                        ...s.savedLayouts,
                    ],
                }));
            },

            loadLayout: (id) => {
                const saved = get().savedLayouts.find((l) => l.id === id);
                if (saved) {
                    set({ layouts: saved.layouts, widgets: saved.widgets });
                }
            },

            resetLayout: () =>
                set({ layouts: DEFAULT_LAYOUTS, widgets: DEFAULT_WIDGETS }),
        }),
        {
            name: 'alphaforge-layout',
            partialize: (state) => ({
                layouts: state.layouts,
                widgets: state.widgets,
                savedLayouts: state.savedLayouts,
            }),
        }
    )
);
