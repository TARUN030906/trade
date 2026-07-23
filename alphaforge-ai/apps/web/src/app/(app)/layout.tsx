"use client";

import React from 'react';
import { AppShell } from '../../components/layout/AppShell';
import { useRequireAuth } from '../../hooks/useAuth';

export default function AppLayout({ children }: { children: React.ReactNode }) {
    const { isLoading } = useRequireAuth();

    if (isLoading) {
        return (
            <div className="min-h-screen bg-slate-50 dark:bg-slate-950 flex items-center justify-center">
                <div className="flex flex-col items-center gap-3 text-slate-500 dark:text-slate-400">
                    <div className="w-10 h-10 border-4 border-violet-600 border-t-transparent rounded-full animate-spin"></div>
                    <span className="font-semibold text-sm">Restoring AlphaForge gateway secure session...</span>
                </div>
            </div>
        );
    }

    return <AppShell>{children}</AppShell>;
}
