'use client';

import { useUIStore } from '../store/ui-store';

export function useCommandPalette() {
    const { commandPaletteOpen, openCommandPalette, closeCommandPalette, toggleCommandPalette } =
        useUIStore();

    return {
        isOpen: commandPaletteOpen,
        open: openCommandPalette,
        close: closeCommandPalette,
        toggle: toggleCommandPalette,
    };
}
