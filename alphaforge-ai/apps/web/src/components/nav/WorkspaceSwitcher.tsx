'use client';

import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { ChevronDown, Check, Building2, Plus } from 'lucide-react';
import { cn } from '../../lib/utils';
import { useAuthStore } from '../../store/auth-store';

const WORKSPACES_MOCK = [
    { id: 'ws-1111-1111', name: 'Alpha Forge Research Core', icon: '🚀' },
    { id: 'ws-2222-2222', name: 'BTC Alpha Testing Suite', icon: '📁' },
    { id: 'ws-3333-3333', name: 'Nifty Options Flow', icon: '📈' }
];

export function WorkspaceSwitcher() {
    const [open, setOpen] = useState(false);
    const { activeWorkspaceId, setActiveWorkspaceId } = useAuthStore();
    const workspaces = WORKSPACES_MOCK;
    const active = workspaces.find((w) => w.id === activeWorkspaceId);

    return (
        <div className="relative">
            <button
                onClick={() => setOpen(!open)}
                aria-haspopup="listbox"
                aria-expanded={open}
                aria-label="Switch workspace"
                className={cn(
                    'flex items-center gap-2 rounded-lg px-2.5 py-1.5 text-sm',
                    'border border-border bg-secondary hover:bg-accent',
                    'transition-colors duration-150',
                    'focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring'
                )}
            >
                <span className="flex h-5 w-5 items-center justify-center text-sm">
                    {active?.icon ?? '🚀'}
                </span>
                <span className="max-w-[120px] truncate font-medium">{active?.name ?? 'Workspace'}</span>
                <ChevronDown className={cn('h-3.5 w-3.5 text-muted-foreground transition-transform', open && 'rotate-180')} />
            </button>

            <AnimatePresence>
                {open && (
                    <>
                        <div className="fixed inset-0 z-40" onClick={() => setOpen(false)} aria-hidden="true" />
                        <motion.div
                            initial={{ opacity: 0, y: -4, scale: 0.97 }}
                            animate={{ opacity: 1, y: 0, scale: 1 }}
                            exit={{ opacity: 0, y: -4, scale: 0.97 }}
                            transition={{ duration: 0.15 }}
                            className="absolute left-0 top-full z-50 mt-1 min-w-[220px] rounded-xl border border-border bg-popover p-1.5 shadow-2xl"
                            role="listbox"
                            aria-label="Workspaces"
                        >
                            <p className="px-2 pb-1 pt-0.5 text-[10px] font-semibold uppercase tracking-widest text-muted-foreground">
                                Workspaces
                            </p>
                            {workspaces.map((ws) => (
                                <button
                                    key={ws.id}
                                    role="option"
                                    aria-selected={ws.id === activeWorkspaceId}
                                    onClick={() => { setActiveWorkspaceId(ws.id); setOpen(false); }}
                                    className={cn(
                                        'flex w-full items-center gap-2.5 rounded-lg px-2.5 py-2 text-sm',
                                        'hover:bg-accent transition-colors',
                                        ws.id === activeWorkspaceId && 'text-primary'
                                    )}
                                >
                                    <span className="text-base">{ws.icon ?? '📁'}</span>
                                    <span className="flex-1 truncate text-left">{ws.name}</span>
                                    {ws.id === activeWorkspaceId && <Check className="h-3.5 w-3.5" />}
                                </button>
                            ))}

                            <div className="my-1 h-px bg-border" />
                            <button
                                className="flex w-full items-center gap-2.5 rounded-lg px-2.5 py-2 text-sm text-muted-foreground hover:bg-accent hover:text-foreground transition-colors"
                                onClick={() => setOpen(false)}
                            >
                                <Plus className="h-3.5 w-3.5" />
                                <span>New Workspace</span>
                            </button>
                            <button
                                className="flex w-full items-center gap-2.5 rounded-lg px-2.5 py-2 text-sm text-muted-foreground hover:bg-accent hover:text-foreground transition-colors"
                                onClick={() => setOpen(false)}
                            >
                                <Building2 className="h-3.5 w-3.5" />
                                <span>Switch Organization</span>
                            </button>
                        </motion.div>
                    </>
                )}
            </AnimatePresence>
        </div>
    );
}
