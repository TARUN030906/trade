'use client';

import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Bell, Pin, X, Check, CheckCheck, Filter } from 'lucide-react';
import { cn } from '../../lib/utils';
import { useNotifications } from '../../hooks/useNotifications';
import { formatRelativeTime } from '../../lib/utils';
import type { NotificationCategory } from '../../types/notification';

const CATEGORY_COLORS: Record<NotificationCategory, string> = {
    alert: 'bg-rose-500',
    trade: 'bg-emerald-500',
    news: 'bg-brand-500',
    system: 'bg-amber-500',
    ai: 'bg-violet-500',
};

const FILTER_TABS = [
    { id: 'all', label: 'All' },
    { id: 'unread', label: 'Unread' },
    { id: 'pinned', label: 'Pinned' },
] as const;

export function NotificationCenter() {
    const [open, setOpen] = useState(false);
    const {
        notifications, unreadCount, filter,
        markAsRead, markAllAsRead, pinNotification, unpinNotification,
        dismiss, setFilter,
    } = useNotifications();

    return (
        <div className="relative">
            <button
                onClick={() => setOpen((o) => !o)}
                aria-label={`Notifications${unreadCount > 0 ? `, ${unreadCount} unread` : ''}`}
                aria-haspopup="dialog"
                aria-expanded={open}
                className={cn(
                    'relative flex h-8 w-8 items-center justify-center rounded-lg',
                    'text-muted-foreground hover:bg-accent hover:text-foreground',
                    'transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring'
                )}
            >
                <Bell className="h-4 w-4" />
                {unreadCount > 0 && (
                    <span className="absolute right-0.5 top-0.5 flex h-4 w-4 items-center justify-center rounded-full bg-destructive text-[9px] font-bold text-white">
                        {unreadCount > 9 ? '9+' : unreadCount}
                    </span>
                )}
            </button>

            <AnimatePresence>
                {open && (
                    <>
                        <div className="fixed inset-0 z-40" onClick={() => setOpen(false)} aria-hidden="true" />
                        <motion.div
                            role="dialog"
                            aria-label="Notifications"
                            initial={{ opacity: 0, y: -8, scale: 0.97 }}
                            animate={{ opacity: 1, y: 0, scale: 1 }}
                            exit={{ opacity: 0, y: -8, scale: 0.97 }}
                            transition={{ duration: 0.2 }}
                            className="absolute right-0 top-full z-50 mt-2 w-[380px] rounded-xl border border-border bg-popover shadow-2xl"
                        >
                            {/* Header */}
                            <div className="flex items-center justify-between border-b border-border px-4 py-3">
                                <div className="flex items-center gap-2">
                                    <h2 className="font-semibold text-sm">Notifications</h2>
                                    {unreadCount > 0 && (
                                        <span className="rounded-full bg-destructive/20 px-2 py-0.5 text-[10px] font-bold text-destructive">
                                            {unreadCount}
                                        </span>
                                    )}
                                </div>
                                <div className="flex items-center gap-1">
                                    {unreadCount > 0 && (
                                        <button
                                            onClick={markAllAsRead}
                                            aria-label="Mark all as read"
                                            title="Mark all as read"
                                            className="flex items-center gap-1 rounded-md px-2 py-1 text-[11px] text-muted-foreground hover:bg-accent hover:text-foreground transition-colors"
                                        >
                                            <CheckCheck className="h-3 w-3" />
                                            All read
                                        </button>
                                    )}
                                </div>
                            </div>

                            {/* Filter tabs */}
                            <div className="flex gap-1 border-b border-border px-4 pt-2 pb-0">
                                {FILTER_TABS.map((tab) => (
                                    <button
                                        key={tab.id}
                                        onClick={() => setFilter(tab.id)}
                                        className={cn(
                                            'rounded-t-md px-3 py-1.5 text-xs font-medium transition-colors',
                                            filter === tab.id
                                                ? 'border-b-2 border-primary text-primary'
                                                : 'text-muted-foreground hover:text-foreground'
                                        )}
                                    >
                                        {tab.label}
                                    </button>
                                ))}
                            </div>

                            {/* List */}
                            <div className="max-h-[360px] overflow-y-auto">
                                {notifications.length === 0 ? (
                                    <div className="flex flex-col items-center justify-center py-12 text-muted-foreground">
                                        <Bell className="mb-2 h-8 w-8 opacity-30" />
                                        <p className="text-sm">No notifications</p>
                                    </div>
                                ) : (
                                    <div className="divide-y divide-border">
                                        {notifications.map((n) => (
                                            <div
                                                key={n.id}
                                                role="article"
                                                onClick={() => markAsRead(n.id)}
                                                className={cn(
                                                    'group relative flex gap-3 px-4 py-3 cursor-pointer',
                                                    'hover:bg-accent/50 transition-colors',
                                                    !n.read && 'bg-primary/5'
                                                )}
                                                aria-label={`${n.title}: ${n.body}`}
                                            >
                                                {/* Category dot */}
                                                <div className="mt-1.5 flex-shrink-0">
                                                    <span className={cn(
                                                        'block h-2 w-2 rounded-full',
                                                        CATEGORY_COLORS[n.category]
                                                    )} />
                                                </div>

                                                {/* Content */}
                                                <div className="flex-1 min-w-0">
                                                    <div className="flex items-start justify-between gap-2">
                                                        <p className={cn(
                                                            'text-xs font-semibold leading-snug',
                                                            n.read ? 'text-muted-foreground' : 'text-foreground'
                                                        )}>
                                                            {n.title}
                                                        </p>
                                                        <span className="flex-shrink-0 text-[10px] text-muted-foreground">
                                                            {formatRelativeTime(new Date(n.timestamp))}
                                                        </span>
                                                    </div>
                                                    <p className="mt-0.5 text-[11px] text-muted-foreground leading-relaxed line-clamp-2">
                                                        {n.body}
                                                    </p>
                                                    {n.action && (
                                                        <a
                                                            href={n.action.href}
                                                            onClick={(e) => e.stopPropagation()}
                                                            className="mt-1 inline-flex items-center text-[10px] font-medium text-primary hover:underline"
                                                        >
                                                            {n.action.label} →
                                                        </a>
                                                    )}
                                                </div>

                                                {/* Actions */}
                                                <div className="flex flex-col gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
                                                    <button
                                                        onClick={(e) => { e.stopPropagation(); n.pinned ? unpinNotification(n.id) : pinNotification(n.id); }}
                                                        aria-label={n.pinned ? 'Unpin' : 'Pin'}
                                                        className={cn(
                                                            'rounded p-1 hover:bg-muted transition-colors',
                                                            n.pinned ? 'text-primary' : 'text-muted-foreground'
                                                        )}
                                                    >
                                                        <Pin className="h-3 w-3" />
                                                    </button>
                                                    <button
                                                        onClick={(e) => { e.stopPropagation(); dismiss(n.id); }}
                                                        aria-label="Dismiss"
                                                        className="rounded p-1 text-muted-foreground hover:bg-muted hover:text-destructive transition-colors"
                                                    >
                                                        <X className="h-3 w-3" />
                                                    </button>
                                                </div>

                                                {/* Unread dot */}
                                                {!n.read && (
                                                    <span className="absolute left-2 top-1/2 h-1.5 w-1.5 -translate-y-1/2 rounded-full bg-primary" />
                                                )}
                                            </div>
                                        ))}
                                    </div>
                                )}
                            </div>
                        </motion.div>
                    </>
                )}
            </AnimatePresence>
        </div>
    );
}
