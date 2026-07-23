'use client';

import React, { useState, useRef, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Search, FileText, Settings, LayoutDashboard, Eye, Cpu, X } from 'lucide-react';
import { useRouter } from 'next/navigation';
import { cn } from '../../lib/utils';
import { NAV_ITEMS_FLAT } from '../../config/navigation';

const QUICK_RESULTS = NAV_ITEMS_FLAT.map((item) => ({
    type: 'page' as const,
    label: item.label,
    href: item.href,
    icon: item.icon,
}));

export function GlobalSearch() {
    const [query, setQuery] = useState('');
    const [focused, setFocused] = useState(false);
    const inputRef = useRef<HTMLInputElement>(null);
    const router = useRouter();

    const results = query.trim()
        ? QUICK_RESULTS.filter((r) => r.label.toLowerCase().includes(query.toLowerCase())).slice(0, 6)
        : [];

    useEffect(() => {
        function handler(e: KeyboardEvent) {
            if (e.key === '/' && !['INPUT', 'TEXTAREA'].includes((e.target as HTMLElement)?.tagName)) {
                e.preventDefault();
                inputRef.current?.focus();
            }
        }
        window.addEventListener('keydown', handler);
        return () => window.removeEventListener('keydown', handler);
    }, []);

    function navigate(href: string) {
        router.push(href);
        setQuery('');
        setFocused(false);
    }

    return (
        <div className="relative w-56 sm:w-72 xl:w-96">
            <div className={cn(
                'flex items-center gap-2 rounded-lg border px-3 py-2',
                'bg-secondary transition-all duration-200',
                focused ? 'border-ring ring-1 ring-ring' : 'border-border hover:border-border/80'
            )}>
                <Search className="h-3.5 w-3.5 flex-shrink-0 text-muted-foreground" />
                <input
                    ref={inputRef}
                    type="search"
                    value={query}
                    onChange={(e) => setQuery(e.target.value)}
                    onFocus={() => setFocused(true)}
                    onBlur={() => setTimeout(() => setFocused(false), 150)}
                    placeholder="Search pages, symbols…"
                    aria-label="Global search"
                    className="w-full bg-transparent text-sm text-foreground placeholder:text-muted-foreground focus:outline-none"
                />
                {query && (
                    <button onClick={() => setQuery('')} aria-label="Clear search" className="text-muted-foreground hover:text-foreground">
                        <X className="h-3.5 w-3.5" />
                    </button>
                )}
                {!query && (
                    <kbd className="hidden rounded border border-border bg-muted px-1.5 py-0.5 text-[9px] text-muted-foreground sm:inline-flex">/</kbd>
                )}
            </div>

            <AnimatePresence>
                {focused && results.length > 0 && (
                    <motion.div
                        initial={{ opacity: 0, y: -4 }}
                        animate={{ opacity: 1, y: 0 }}
                        exit={{ opacity: 0, y: -4 }}
                        transition={{ duration: 0.15 }}
                        className="absolute left-0 top-full z-50 mt-1 w-full rounded-xl border border-border bg-popover p-1.5 shadow-2xl"
                        role="listbox"
                        aria-label="Search results"
                    >
                        <p className="px-2 pb-1 text-[10px] font-semibold uppercase tracking-widest text-muted-foreground">
                            Pages
                        </p>
                        {results.map((r) => (
                            <button
                                key={r.href}
                                role="option"
                                onClick={() => navigate(r.href)}
                                className="flex w-full items-center gap-2.5 rounded-lg px-2.5 py-2 text-sm hover:bg-accent transition-colors"
                            >
                                <LayoutDashboard className="h-3.5 w-3.5 text-muted-foreground" />
                                <span>{r.label}</span>
                            </button>
                        ))}
                    </motion.div>
                )}
            </AnimatePresence>
        </div>
    );
}
