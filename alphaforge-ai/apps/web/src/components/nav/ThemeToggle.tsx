'use client';

import React, { useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Sun, Moon, Monitor } from 'lucide-react';
import { useTheme } from 'next-themes';
import { cn } from '../../lib/utils';

type ThemeVal = 'dark' | 'light' | 'system';

const THEMES: { id: ThemeVal; icon: React.ReactNode; label: string }[] = [
    { id: 'dark', icon: <Moon className="h-3.5 w-3.5" />, label: 'Dark' },
    { id: 'light', icon: <Sun className="h-3.5 w-3.5" />, label: 'Light' },
    { id: 'system', icon: <Monitor className="h-3.5 w-3.5" />, label: 'System' },
];

export function ThemeToggle() {
    const { theme, setTheme, resolvedTheme } = useTheme();

    function cycle() {
        const order: ThemeVal[] = ['dark', 'light', 'system'];
        const idx = order.indexOf((theme as ThemeVal) ?? 'dark');
        setTheme(order[(idx + 1) % order.length]);
    }

    const current = THEMES.find((t) => t.id === theme) ?? THEMES[0];

    return (
        <button
            onClick={cycle}
            aria-label={`Current theme: ${current.label}. Click to switch.`}
            title={`Theme: ${current.label}`}
            className={cn(
                'flex h-8 w-8 items-center justify-center rounded-lg',
                'text-muted-foreground hover:bg-accent hover:text-foreground',
                'transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring'
            )}
        >
            <AnimatePresence mode="wait" initial={false}>
                <motion.span
                    key={current.id}
                    initial={{ rotate: -30, opacity: 0 }}
                    animate={{ rotate: 0, opacity: 1 }}
                    exit={{ rotate: 30, opacity: 0 }}
                    transition={{ duration: 0.2 }}
                    className="flex items-center justify-center"
                >
                    {current.icon}
                </motion.span>
            </AnimatePresence>
        </button>
    );
}
