'use client';

import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Plus, Bell, BookOpen, Eye, Cpu } from 'lucide-react';
import { cn } from '../../lib/utils';

const QUICK_ACTIONS = [
    { icon: <Bell className="h-3.5 w-3.5" />, label: 'Create Alert', href: '/alerts' },
    { icon: <Eye className="h-3.5 w-3.5" />, label: 'New Watchlist', href: '/watchlists' },
    { icon: <Cpu className="h-3.5 w-3.5" />, label: 'New Strategy', href: '/strategies' },
    { icon: <BookOpen className="h-3.5 w-3.5" />, label: 'Paper Trade', href: '/paper-trading' },
];

export function QuickCreate() {
    const [open, setOpen] = useState(false);

    return (
        <div className="relative">
            <button
                onClick={() => setOpen((o) => !o)}
                aria-haspopup="menu"
                aria-expanded={open}
                aria-label="Quick create"
                title="Quick create"
                className={cn(
                    'flex h-8 w-8 items-center justify-center rounded-lg',
                    'bg-primary text-primary-foreground hover:bg-primary/90',
                    'transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring'
                )}
            >
                <motion.span
                    animate={{ rotate: open ? 45 : 0 }}
                    transition={{ duration: 0.2 }}
                    className="flex items-center justify-center"
                >
                    <Plus className="h-4 w-4" />
                </motion.span>
            </button>

            <AnimatePresence>
                {open && (
                    <>
                        <div className="fixed inset-0 z-40" onClick={() => setOpen(false)} aria-hidden="true" />
                        <motion.div
                            role="menu"
                            aria-label="Quick create actions"
                            initial={{ opacity: 0, y: -4, scale: 0.97 }}
                            animate={{ opacity: 1, y: 0, scale: 1 }}
                            exit={{ opacity: 0, y: -4, scale: 0.97 }}
                            transition={{ duration: 0.15 }}
                            className="absolute right-0 top-full z-50 mt-1 min-w-[180px] rounded-xl border border-border bg-popover p-1.5 shadow-2xl"
                        >
                            {QUICK_ACTIONS.map((action) => (
                                <a
                                    key={action.href}
                                    href={action.href}
                                    role="menuitem"
                                    onClick={() => setOpen(false)}
                                    className="flex items-center gap-2.5 rounded-lg px-2.5 py-2 text-sm text-foreground hover:bg-accent transition-colors"
                                >
                                    <span className="text-muted-foreground">{action.icon}</span>
                                    {action.label}
                                </a>
                            ))}
                        </motion.div>
                    </>
                )}
            </AnimatePresence>
        </div>
    );
}
