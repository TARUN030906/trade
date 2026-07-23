'use client';

import React, { useCallback } from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { motion, AnimatePresence } from 'framer-motion';
import {
    LayoutDashboard, TrendingUp, BarChart2, Eye, Filter, GitBranch,
    Briefcase, BookOpen, Cpu, FlaskConical, PieChart, Newspaper,
    Bot, FileText, Bell, Settings, Shield, ChevronLeft, ChevronRight,
    Zap, CreditCard, Terminal, Lock, Activity, Globe,
} from 'lucide-react';
import { cn } from '../../lib/utils';
import { useUIStore } from '../../store/ui-store';
import { NAV_GROUPS } from '../../config/navigation';
import type { NavItem } from '../../types/navigation';

const ICON_MAP: Record<string, React.ComponentType<{ className?: string }>> = {
    LayoutDashboard, TrendingUp, BarChart2, Eye, Filter, GitBranch,
    Briefcase, BookOpen, Cpu, FlaskConical, PieChart, Newspaper,
    Bot, FileText, Bell, Settings, Shield, CreditCard, Terminal, Lock, Activity, Globe,
};

function NavIcon({ name, className }: { name: string; className?: string }) {
    const Icon = ICON_MAP[name];
    if (!Icon) return null;
    return <Icon className={className} />;
}

interface SidebarItemProps {
    item: NavItem;
    collapsed: boolean;
    active: boolean;
}

function SidebarItem({ item, collapsed, active }: SidebarItemProps) {
    return (
        <Link
            href={item.href}
            aria-label={item.label}
            aria-current={active ? 'page' : undefined}
            className={cn(
                'group relative flex items-center gap-3 rounded-lg px-2.5 py-2 text-sm font-medium',
                'transition-all duration-150 ease-out',
                'focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring',
                active
                    ? 'bg-primary/15 text-primary'
                    : 'text-muted-foreground hover:bg-accent hover:text-foreground'
            )}
        >
            {/* Active indicator */}
            {active && (
                <motion.span
                    layoutId="nav-active"
                    className="absolute left-0 top-1/2 h-5 w-0.5 -translate-y-1/2 rounded-full bg-primary"
                    transition={{ type: 'spring', stiffness: 300, damping: 30 }}
                />
            )}

            <NavIcon name={item.icon} className="h-4 w-4 flex-shrink-0" />

            <AnimatePresence initial={false}>
                {!collapsed && (
                    <motion.span
                        initial={{ opacity: 0, width: 0 }}
                        animate={{ opacity: 1, width: 'auto' }}
                        exit={{ opacity: 0, width: 0 }}
                        transition={{ duration: 0.2 }}
                        className="flex-1 truncate"
                    >
                        {item.label}
                    </motion.span>
                )}
            </AnimatePresence>

            {/* Badge */}
            {!collapsed && item.badge !== undefined && (
                <span
                    className={cn(
                        'ml-auto flex h-5 min-w-[20px] items-center justify-center rounded-full px-1.5 text-[10px] font-semibold',
                        item.badgeVariant === 'danger'
                            ? 'bg-destructive/20 text-destructive'
                            : item.badgeVariant === 'success'
                                ? 'bg-emerald-500/20 text-emerald-400'
                                : item.badgeVariant === 'warning'
                                    ? 'bg-amber-500/20 text-amber-400'
                                    : 'bg-muted text-muted-foreground'
                    )}
                >
                    {item.badge}
                </span>
            )}

            {/* New label */}
            {!collapsed && item.isNew && (
                <span className="ml-auto rounded-full bg-brand-600/20 px-1.5 py-0.5 text-[9px] font-bold uppercase tracking-wider text-brand-400">
                    New
                </span>
            )}

            {/* Tooltip for collapsed state */}
            {collapsed && (
                <div className="pointer-events-none absolute left-full top-1/2 z-50 ml-2 -translate-y-1/2 whitespace-nowrap rounded-md bg-popover px-2.5 py-1.5 text-xs text-popover-foreground shadow-lg opacity-0 transition-opacity group-hover:opacity-100 border border-border">
                    {item.label}
                    {item.badge !== undefined && (
                        <span className="ml-1.5 rounded-full bg-destructive/20 px-1 text-[9px] text-destructive">
                            {item.badge}
                        </span>
                    )}
                </div>
            )}
        </Link>
    );
}

export function Sidebar() {
    const pathname = usePathname();
    const { sidebarCollapsed, toggleSidebarCollapsed, sidebarOpen, setSidebarOpen } = useUIStore();

    const isActive = useCallback(
        (href: string) => pathname === href || pathname.startsWith(href + '/'),
        [pathname]
    );

    const userRole = 'admin'; // placeholder — connect auth later

    return (
        <>
            {/* Mobile overlay */}
            <AnimatePresence>
                {sidebarOpen && (
                    <motion.div
                        initial={{ opacity: 0 }}
                        animate={{ opacity: 1 }}
                        exit={{ opacity: 0 }}
                        className="fixed inset-0 z-30 bg-black/60 backdrop-blur-sm lg:hidden"
                        onClick={() => setSidebarOpen(false)}
                        aria-hidden="true"
                    />
                )}
            </AnimatePresence>

            <motion.aside
                role="navigation"
                aria-label="Main navigation"
                initial={false}
                animate={{
                    width: sidebarCollapsed ? 60 : 240,
                    x: 0,
                }}
                transition={{ type: 'spring', stiffness: 300, damping: 35 }}
                className={cn(
                    'fixed left-0 top-0 z-40 flex h-full flex-col',
                    'bg-sidebar border-r border-sidebar-border',
                    'overflow-hidden',
                    // Mobile
                    'lg:translate-x-0',
                    sidebarOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'
                )}
                style={{ paddingTop: 'var(--topnav-height)' }}
            >
                {/* Logo area */}
                <div className={cn(
                    'flex items-center gap-2.5 border-b border-sidebar-border px-3 py-3',
                    sidebarCollapsed && 'justify-center px-2'
                )}>
                    <div className="flex h-7 w-7 flex-shrink-0 items-center justify-center rounded-lg bg-primary/20">
                        <Zap className="h-4 w-4 text-primary" />
                    </div>
                    <AnimatePresence initial={false}>
                        {!sidebarCollapsed && (
                            <motion.div
                                initial={{ opacity: 0, width: 0 }}
                                animate={{ opacity: 1, width: 'auto' }}
                                exit={{ opacity: 0, width: 0 }}
                                transition={{ duration: 0.2 }}
                                className="overflow-hidden"
                            >
                                <p className="whitespace-nowrap text-sm font-bold text-gradient">
                                    AlphaForge AI
                                </p>
                                <p className="whitespace-nowrap text-[10px] text-muted-foreground">
                                    v1.0.0-beta
                                </p>
                            </motion.div>
                        )}
                    </AnimatePresence>
                </div>

                {/* Navigation */}
                <nav className="flex-1 overflow-y-auto overflow-x-hidden py-2 no-scrollbar">
                    {NAV_GROUPS.map((group) => {
                        const visibleItems = group.items.filter(
                            (item) => !item.requiredRole || item.requiredRole === userRole
                        );
                        if (visibleItems.length === 0) return null;

                        return (
                            <div key={group.id} className="mb-1 px-2">
                                <AnimatePresence initial={false}>
                                    {!sidebarCollapsed && (
                                        <motion.p
                                            initial={{ opacity: 0, height: 0 }}
                                            animate={{ opacity: 1, height: 'auto' }}
                                            exit={{ opacity: 0, height: 0 }}
                                            transition={{ duration: 0.15 }}
                                            className="mb-1 overflow-hidden px-2.5 text-[10px] font-semibold uppercase tracking-widest text-muted-foreground/60"
                                        >
                                            {group.label}
                                        </motion.p>
                                    )}
                                </AnimatePresence>
                                <div className="space-y-0.5">
                                    {visibleItems.map((item) => (
                                        <SidebarItem
                                            key={item.id}
                                            item={item}
                                            collapsed={sidebarCollapsed}
                                            active={isActive(item.href)}
                                        />
                                    ))}
                                </div>
                            </div>
                        );
                    })}
                </nav>

                {/* Collapse toggle */}
                <div className="border-t border-sidebar-border p-2">
                    <button
                        onClick={toggleSidebarCollapsed}
                        aria-label={sidebarCollapsed ? 'Expand sidebar' : 'Collapse sidebar'}
                        className={cn(
                            'flex w-full items-center justify-center gap-2 rounded-lg px-2.5 py-2',
                            'text-muted-foreground hover:bg-accent hover:text-foreground',
                            'transition-colors duration-150',
                            'focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring'
                        )}
                    >
                        {sidebarCollapsed ? (
                            <ChevronRight className="h-4 w-4" />
                        ) : (
                            <>
                                <ChevronLeft className="h-4 w-4" />
                                <span className="text-xs">Collapse</span>
                            </>
                        )}
                    </button>
                </div>
            </motion.aside>
        </>
    );
}
