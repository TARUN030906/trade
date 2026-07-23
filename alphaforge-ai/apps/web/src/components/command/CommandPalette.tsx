'use client';

import React, { useEffect, useCallback } from 'react';
import { Command } from 'cmdk';
import { motion, AnimatePresence } from 'framer-motion';
import {
    LayoutDashboard, TrendingUp, BarChart2, Eye, Filter, GitBranch,
    Briefcase, BookOpen, Cpu, FlaskConical, PieChart, Newspaper,
    Bot, FileText, Bell, Settings, Shield, Search, Moon, Sun, Monitor,
    Zap,
} from 'lucide-react';
import { useRouter } from 'next/navigation';
import { useTheme } from 'next-themes';
import { cn } from '../../lib/utils';
import { useCommandPalette } from '../../hooks/useCommandPalette';
import { NAV_GROUPS } from '../../config/navigation';
import { useUIStore } from '../../store/ui-store';

const ICON_MAP: Record<string, React.ComponentType<{ className?: string }>> = {
    LayoutDashboard, TrendingUp, BarChart2, Eye, Filter, GitBranch,
    Briefcase, BookOpen, Cpu, FlaskConical, PieChart, Newspaper,
    Bot, FileText, Bell, Settings, Shield,
};

function NavIcon({ name }: { name: string }) {
    const Icon = ICON_MAP[name];
    return Icon ? <Icon className="h-4 w-4" /> : <LayoutDashboard className="h-4 w-4" />;
}

export function CommandPalette() {
    const { isOpen, close } = useCommandPalette();
    const router = useRouter();
    const { setTheme } = useTheme();
    const { toggleSidebarCollapsed } = useUIStore();

    // Close on escape
    useEffect(() => {
        if (!isOpen) return;
        function handler(e: KeyboardEvent) {
            if (e.key === 'Escape') close();
        }
        window.addEventListener('keydown', handler);
        return () => window.removeEventListener('keydown', handler);
    }, [isOpen, close]);

    function runCommand(cb: () => void) {
        close();
        cb();
    }

    return (
        <AnimatePresence>
            {isOpen && (
                <>
                    {/* Backdrop */}
                    <motion.div
                        initial={{ opacity: 0 }}
                        animate={{ opacity: 1 }}
                        exit={{ opacity: 0 }}
                        transition={{ duration: 0.15 }}
                        className="fixed inset-0 z-[100] bg-black/60 backdrop-blur-sm"
                        onClick={close}
                        aria-hidden="true"
                    />

                    {/* Panel */}
                    <motion.div
                        initial={{ opacity: 0, scale: 0.95, y: -20 }}
                        animate={{ opacity: 1, scale: 1, y: 0 }}
                        exit={{ opacity: 0, scale: 0.95, y: -20 }}
                        transition={{ type: 'spring', stiffness: 400, damping: 35 }}
                        className="fixed left-1/2 top-[18%] z-[101] w-full max-w-[560px] -translate-x-1/2"
                        role="dialog"
                        aria-modal="true"
                        aria-label="Command palette"
                    >
                        <Command
                            className="rounded-2xl border border-border bg-popover shadow-2xl overflow-hidden"
                            loop
                        >
                            {/* Search input */}
                            <div className="flex items-center gap-3 border-b border-border px-4">
                                <Search className="h-4 w-4 flex-shrink-0 text-muted-foreground" />
                                <Command.Input
                                    placeholder="Search commands, pages, symbols…"
                                    className="flex-1 bg-transparent py-4 text-sm text-foreground placeholder:text-muted-foreground focus:outline-none"
                                    aria-label="Command search"
                                    autoFocus
                                />
                                <kbd className="rounded border border-border bg-muted px-1.5 py-0.5 text-[10px] font-mono text-muted-foreground">
                                    ESC
                                </kbd>
                            </div>

                            <Command.List className="max-h-[400px] overflow-y-auto p-2">
                                <Command.Empty className="py-8 text-center text-sm text-muted-foreground">
                                    No results found.
                                </Command.Empty>

                                {/* Navigation group */}
                                <Command.Group heading="Navigation" className="[&>div[cmdk-group-heading]]:px-2 [&>div[cmdk-group-heading]]:pb-1 [&>div[cmdk-group-heading]]:pt-2 [&>div[cmdk-group-heading]]:text-[10px] [&>div[cmdk-group-heading]]:font-semibold [&>div[cmdk-group-heading]]:uppercase [&>div[cmdk-group-heading]]:tracking-widest [&>div[cmdk-group-heading]]:text-muted-foreground">
                                    {NAV_GROUPS.flatMap((g) => g.items).map((item) => (
                                        <Command.Item
                                            key={item.id}
                                            value={`nav-${item.label}`}
                                            onSelect={() => runCommand(() => router.push(item.href))}
                                            className={cn(
                                                'flex cursor-pointer items-center gap-3 rounded-lg px-3 py-2.5 text-sm',
                                                'text-foreground',
                                                'data-[selected=true]:bg-accent data-[selected=true]:text-accent-foreground',
                                                'transition-colors'
                                            )}
                                        >
                                            <span className="text-muted-foreground">
                                                <NavIcon name={item.icon} />
                                            </span>
                                            <span>{item.label}</span>
                                            {item.isNew && (
                                                <span className="ml-auto rounded-full bg-brand-600/20 px-1.5 py-0.5 text-[9px] font-bold uppercase tracking-wider text-brand-400">
                                                    New
                                                </span>
                                            )}
                                        </Command.Item>
                                    ))}
                                </Command.Group>

                                {/* Theme group */}
                                <Command.Group heading="Theme" className="[&>div[cmdk-group-heading]]:px-2 [&>div[cmdk-group-heading]]:pb-1 [&>div[cmdk-group-heading]]:pt-2 [&>div[cmdk-group-heading]]:text-[10px] [&>div[cmdk-group-heading]]:font-semibold [&>div[cmdk-group-heading]]:uppercase [&>div[cmdk-group-heading]]:tracking-widest [&>div[cmdk-group-heading]]:text-muted-foreground">
                                    <Command.Item
                                        value="theme dark"
                                        onSelect={() => runCommand(() => setTheme('dark'))}
                                        className="flex cursor-pointer items-center gap-3 rounded-lg px-3 py-2.5 text-sm text-foreground data-[selected=true]:bg-accent data-[selected=true]:text-accent-foreground transition-colors"
                                    >
                                        <Moon className="h-4 w-4 text-muted-foreground" />
                                        <span>Dark Theme</span>
                                    </Command.Item>
                                    <Command.Item
                                        value="theme light"
                                        onSelect={() => runCommand(() => setTheme('light'))}
                                        className="flex cursor-pointer items-center gap-3 rounded-lg px-3 py-2.5 text-sm text-foreground data-[selected=true]:bg-accent data-[selected=true]:text-accent-foreground transition-colors"
                                    >
                                        <Sun className="h-4 w-4 text-muted-foreground" />
                                        <span>Light Theme</span>
                                    </Command.Item>
                                    <Command.Item
                                        value="theme system"
                                        onSelect={() => runCommand(() => setTheme('system'))}
                                        className="flex cursor-pointer items-center gap-3 rounded-lg px-3 py-2.5 text-sm text-foreground data-[selected=true]:bg-accent data-[selected=true]:text-accent-foreground transition-colors"
                                    >
                                        <Monitor className="h-4 w-4 text-muted-foreground" />
                                        <span>System Theme</span>
                                    </Command.Item>
                                </Command.Group>

                                {/* Workspace group */}
                                <Command.Group heading="Workspace" className="[&>div[cmdk-group-heading]]:px-2 [&>div[cmdk-group-heading]]:pb-1 [&>div[cmdk-group-heading]]:pt-2 [&>div[cmdk-group-heading]]:text-[10px] [&>div[cmdk-group-heading]]:font-semibold [&>div[cmdk-group-heading]]:uppercase [&>div[cmdk-group-heading]]:tracking-widest [&>div[cmdk-group-heading]]:text-muted-foreground">
                                    <Command.Item
                                        value="toggle sidebar"
                                        onSelect={() => runCommand(toggleSidebarCollapsed)}
                                        className="flex cursor-pointer items-center gap-3 rounded-lg px-3 py-2.5 text-sm text-foreground data-[selected=true]:bg-accent data-[selected=true]:text-accent-foreground transition-colors"
                                    >
                                        <Zap className="h-4 w-4 text-muted-foreground" />
                                        <span>Toggle Sidebar</span>
                                        <kbd className="ml-auto rounded border border-border bg-muted px-1.5 py-0.5 text-[9px] font-mono text-muted-foreground">
                                            Ctrl B
                                        </kbd>
                                    </Command.Item>
                                </Command.Group>
                            </Command.List>

                            {/* Footer */}
                            <div className="border-t border-border px-4 py-2.5 flex items-center gap-4 text-[10px] text-muted-foreground">
                                <span className="flex items-center gap-1"><kbd className="rounded border border-border bg-muted px-1 py-0.5 font-mono">↑↓</kbd> navigate</span>
                                <span className="flex items-center gap-1"><kbd className="rounded border border-border bg-muted px-1 py-0.5 font-mono">↵</kbd> select</span>
                                <span className="flex items-center gap-1"><kbd className="rounded border border-border bg-muted px-1 py-0.5 font-mono">ESC</kbd> close</span>
                            </div>
                        </Command>
                    </motion.div>
                </>
            )}
        </AnimatePresence>
    );
}
