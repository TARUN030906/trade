'use client';

import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { User, Settings, LogOut, ChevronDown, Shield } from 'lucide-react';
import { cn } from '../../lib/utils';

export function UserMenu() {
    const [open, setOpen] = useState(false);

    return (
        <div className="relative">
            <button
                onClick={() => setOpen((o) => !o)}
                aria-haspopup="menu"
                aria-expanded={open}
                aria-label="User menu"
                className={cn(
                    'flex items-center gap-2 rounded-lg px-2 py-1.5',
                    'hover:bg-accent transition-colors',
                    'focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring'
                )}
            >
                <div className="flex h-6 w-6 items-center justify-center rounded-full bg-gradient-to-br from-brand-500 to-violet-600 text-[10px] font-bold text-white">
                    AF
                </div>
                <div className="hidden sm:block text-left">
                    <p className="text-xs font-medium leading-none">Admin User</p>
                    <p className="text-[10px] text-muted-foreground leading-none mt-0.5">admin@alphaforge.ai</p>
                </div>
                <ChevronDown className={cn('h-3 w-3 text-muted-foreground hidden sm:block transition-transform', open && 'rotate-180')} />
            </button>

            <AnimatePresence>
                {open && (
                    <>
                        <div className="fixed inset-0 z-40" onClick={() => setOpen(false)} aria-hidden="true" />
                        <motion.div
                            role="menu"
                            aria-label="User menu"
                            initial={{ opacity: 0, y: -4, scale: 0.97 }}
                            animate={{ opacity: 1, y: 0, scale: 1 }}
                            exit={{ opacity: 0, y: -4, scale: 0.97 }}
                            transition={{ duration: 0.15 }}
                            className="absolute right-0 top-full z-50 mt-1 min-w-[200px] rounded-xl border border-border bg-popover p-1.5 shadow-2xl"
                        >
                            <div className="border-b border-border px-3 pb-2 pt-1">
                                <p className="text-sm font-semibold">Admin User</p>
                                <p className="text-[11px] text-muted-foreground">admin@alphaforge.ai</p>
                                <span className="mt-1 inline-flex items-center gap-1 rounded-full bg-brand-500/15 px-2 py-0.5 text-[9px] font-semibold uppercase tracking-wide text-brand-400">
                                    <Shield className="h-2.5 w-2.5" /> Admin
                                </span>
                            </div>

                            <div className="mt-1 space-y-0.5">
                                <MenuItem icon={<User className="h-3.5 w-3.5" />} label="Profile" onClick={() => setOpen(false)} />
                                <MenuItem icon={<Settings className="h-3.5 w-3.5" />} label="Settings" onClick={() => setOpen(false)} />
                                <div className="my-1 h-px bg-border" />
                                <MenuItem
                                    icon={<LogOut className="h-3.5 w-3.5" />}
                                    label="Sign Out"
                                    onClick={() => setOpen(false)}
                                    danger
                                />
                            </div>
                        </motion.div>
                    </>
                )}
            </AnimatePresence>
        </div>
    );
}

function MenuItem({ icon, label, onClick, danger = false }: {
    icon: React.ReactNode;
    label: string;
    onClick: () => void;
    danger?: boolean;
}) {
    return (
        <button
            role="menuitem"
            onClick={onClick}
            className={cn(
                'flex w-full items-center gap-2.5 rounded-lg px-2.5 py-2 text-sm transition-colors',
                danger
                    ? 'text-destructive hover:bg-destructive/10'
                    : 'text-foreground hover:bg-accent'
            )}
        >
            {icon}
            <span>{label}</span>
        </button>
    );
}
