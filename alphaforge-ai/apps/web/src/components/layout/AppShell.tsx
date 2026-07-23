'use client';

import React from 'react';
import { motion } from 'framer-motion';
import { cn } from '../../lib/utils';
import { useUIStore } from '../../store/ui-store';
import { Sidebar } from './Sidebar';
import { TopNav } from './TopNav';
import { Footer } from './Footer';
import { CommandPalette } from '../command/CommandPalette';
import { useGlobalShortcuts } from '../../hooks/useKeyboard';

interface AppShellProps {
    children: React.ReactNode;
}

export function AppShell({ children }: AppShellProps) {
    // Register global keyboard shortcuts
    useGlobalShortcuts();

    const { sidebarCollapsed } = useUIStore();

    return (
        <div className="flex h-screen overflow-hidden bg-background" aria-label="Application shell">
            {/* Sidebar */}
            <Sidebar />

            {/* Main area — offset by sidebar width */}
            <motion.div
                animate={{
                    marginLeft: sidebarCollapsed ? 60 : 240,
                }}
                transition={{ type: 'spring', stiffness: 300, damping: 35 }}
                className="flex min-w-0 flex-1 flex-col overflow-hidden"
            >
                {/* Top navigation */}
                <TopNav />

                {/* Page content */}
                <main
                    id="main-content"
                    role="main"
                    className={cn(
                        'flex-1 overflow-y-auto',
                        'pt-[var(--topnav-height)]',
                    )}
                    tabIndex={-1}
                >
                    {children}
                </main>

                {/* Footer */}
                <Footer />
            </motion.div>

            {/* Global command palette portal */}
            <CommandPalette />
        </div>
    );
}
