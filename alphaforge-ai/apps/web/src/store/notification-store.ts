import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import type { Notification } from '../types/notification';

type FilterType = 'all' | 'unread' | 'pinned';

interface NotificationState {
    notifications: Notification[];
    filter: FilterType;
    unreadCount: number;

    // Actions
    addNotification: (n: Notification) => void;
    markAsRead: (id: string) => void;
    markAllAsRead: () => void;
    pinNotification: (id: string) => void;
    unpinNotification: (id: string) => void;
    dismissNotification: (id: string) => void;
    dismissAll: () => void;
    setFilter: (filter: FilterType) => void;
}

const SAMPLE_NOTIFICATIONS: Notification[] = [
    {
        id: '1',
        title: 'Market Alert',
        body: 'NIFTY 50 has crossed 22,500 resistance level.',
        category: 'alert',
        priority: 'high',
        read: false,
        pinned: true,
        timestamp: new Date(Date.now() - 1000 * 60 * 5),
        action: { label: 'View Chart', href: '/charts' },
    },
    {
        id: '2',
        title: 'Strategy Triggered',
        body: 'Momentum breakout strategy has fired a BUY signal on RELIANCE.',
        category: 'trade',
        priority: 'critical',
        read: false,
        pinned: false,
        timestamp: new Date(Date.now() - 1000 * 60 * 15),
        action: { label: 'Review Signal', href: '/strategies' },
    },
    {
        id: '3',
        title: 'Backtest Complete',
        body: 'Your MACD Crossover backtest finished with 18.4% annual return.',
        category: 'system',
        priority: 'medium',
        read: true,
        pinned: false,
        timestamp: new Date(Date.now() - 1000 * 60 * 60),
        action: { label: 'View Report', href: '/backtesting' },
    },
    {
        id: '4',
        title: 'AI Insight',
        body: 'Unusual options activity detected in BANKNIFTY — potential breakout approaching.',
        category: 'ai',
        priority: 'medium',
        read: false,
        pinned: false,
        timestamp: new Date(Date.now() - 1000 * 60 * 90),
        action: { label: 'View Insight', href: '/ai-assistant' },
    },
    {
        id: '5',
        title: 'News Flash',
        body: 'RBI keeps repo rate unchanged at 6.5% in latest monetary policy meeting.',
        category: 'news',
        priority: 'low',
        read: true,
        pinned: false,
        timestamp: new Date(Date.now() - 1000 * 60 * 120),
        action: { label: 'Read More', href: '/news' },
    },
];

export const useNotificationStore = create<NotificationState>()(
    persist(
        (set) => ({
            notifications: SAMPLE_NOTIFICATIONS,
            filter: 'all',
            unreadCount: SAMPLE_NOTIFICATIONS.filter((n) => !n.read).length,

            addNotification: (n) =>
                set((s) => ({
                    notifications: [n, ...s.notifications],
                    unreadCount: s.unreadCount + (n.read ? 0 : 1),
                })),

            markAsRead: (id) =>
                set((s) => {
                    const updated = s.notifications.map((n) =>
                        n.id === id ? { ...n, read: true } : n
                    );
                    return {
                        notifications: updated,
                        unreadCount: updated.filter((n) => !n.read).length,
                    };
                }),

            markAllAsRead: () =>
                set((s) => ({
                    notifications: s.notifications.map((n) => ({ ...n, read: true })),
                    unreadCount: 0,
                })),

            pinNotification: (id) =>
                set((s) => ({
                    notifications: s.notifications.map((n) =>
                        n.id === id ? { ...n, pinned: true } : n
                    ),
                })),

            unpinNotification: (id) =>
                set((s) => ({
                    notifications: s.notifications.map((n) =>
                        n.id === id ? { ...n, pinned: false } : n
                    ),
                })),

            dismissNotification: (id) =>
                set((s) => {
                    const dismissed = s.notifications.find((n) => n.id === id);
                    return {
                        notifications: s.notifications.filter((n) => n.id !== id),
                        unreadCount: dismissed && !dismissed.read
                            ? s.unreadCount - 1
                            : s.unreadCount,
                    };
                }),

            dismissAll: () => set({ notifications: [], unreadCount: 0 }),

            setFilter: (filter) => set({ filter }),
        }),
        {
            name: 'alphaforge-notifications',
            partialize: (state) => ({
                notifications: state.notifications.slice(0, 50),
            }),
        }
    )
);
