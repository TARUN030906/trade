import { create } from 'zustand';
import { persist } from 'zustand/middleware';

export type Theme = 'dark' | 'light' | 'system';

interface ThemeState {
    theme: Theme;
    resolvedTheme: 'dark' | 'light';
    setTheme: (theme: Theme) => void;
    cycleTheme: () => void;
    setResolvedTheme: (resolved: 'dark' | 'light') => void;
}

const CYCLE_ORDER: Theme[] = ['dark', 'light', 'system'];

export const useThemeStore = create<ThemeState>()(
    persist(
        (set, get) => ({
            theme: 'dark',
            resolvedTheme: 'dark',

            setTheme: (theme) => set({ theme }),
            cycleTheme: () => {
                const current = get().theme;
                const idx = CYCLE_ORDER.indexOf(current);
                const next = CYCLE_ORDER[(idx + 1) % CYCLE_ORDER.length];
                set({ theme: next });
            },
            setResolvedTheme: (resolved) => set({ resolvedTheme: resolved }),
        }),
        {
            name: 'alphaforge-theme',
            partialize: (state) => ({ theme: state.theme }),
        }
    )
);
