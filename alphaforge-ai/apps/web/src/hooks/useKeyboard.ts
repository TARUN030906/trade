'use client';

import { useEffect } from 'react';
import { useUIStore } from '../store/ui-store';

interface Shortcut {
    key: string;
    metaKey?: boolean;
    ctrlKey?: boolean;
    shiftKey?: boolean;
    action: () => void;
    description?: string;
}

export function useKeyboard(shortcuts: Shortcut[]) {
    useEffect(() => {
        function handler(e: KeyboardEvent) {
            for (const shortcut of shortcuts) {
                const keyMatch = e.key.toLowerCase() === shortcut.key.toLowerCase();
                const metaMatch = shortcut.metaKey ? e.metaKey : true;
                const ctrlMatch = shortcut.ctrlKey ? e.ctrlKey : true;
                const shiftMatch = shortcut.shiftKey ? e.shiftKey : true;

                if (keyMatch && metaMatch && ctrlMatch && shiftMatch) {
                    // Don't fire if user is typing in an input
                    const tag = (e.target as HTMLElement)?.tagName;
                    if ((tag === 'INPUT' || tag === 'TEXTAREA') && !shortcut.metaKey && !shortcut.ctrlKey) {
                        continue;
                    }
                    e.preventDefault();
                    shortcut.action();
                    break;
                }
            }
        }

        window.addEventListener('keydown', handler);
        return () => window.removeEventListener('keydown', handler);
    }, [shortcuts]);
}

export function useGlobalShortcuts() {
    const { toggleCommandPalette, toggleSidebarCollapsed } = useUIStore();

    useKeyboard([
        {
            key: 'k',
            ctrlKey: true,
            action: toggleCommandPalette,
            description: 'Open command palette',
        },
        {
            key: 'k',
            metaKey: true,
            action: toggleCommandPalette,
            description: 'Open command palette',
        },
        {
            key: 'b',
            ctrlKey: true,
            action: toggleSidebarCollapsed,
            description: 'Toggle sidebar',
        },
    ]);
}
