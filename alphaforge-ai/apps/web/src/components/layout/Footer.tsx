'use client';

import React from 'react';
import { Activity } from 'lucide-react';

export function Footer() {
    return (
        <footer
            role="contentinfo"
            className="flex items-center justify-between border-t border-border bg-background/50 px-4 py-2 text-[11px] text-muted-foreground"
        >
            <div className="flex items-center gap-2">
                <Activity className="h-3 w-3 text-emerald-400" />
                <span>All systems operational</span>
            </div>

            <div className="flex items-center gap-4">
                <span>AlphaForge AI</span>
                <span className="opacity-40">·</span>
                <span>v1.0.0-beta</span>
                <span className="opacity-40">·</span>
                <span>© {new Date().getFullYear()}</span>
            </div>
        </footer>
    );
}
