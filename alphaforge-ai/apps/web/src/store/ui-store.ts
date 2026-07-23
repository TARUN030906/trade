import { create } from 'zustand';
import { persist } from 'zustand/middleware';

interface UIState {
    sidebarOpen: boolean;
    sidebarCollapsed: boolean;
    commandPaletteOpen: boolean;
    notificationsOpen: boolean;
    widgetLibraryOpen: boolean;
    dashboardEditMode: boolean;
    activeModal: string | null;

    // Actions
    toggleSidebar: () => void;
    setSidebarOpen: (open: boolean) => void;
    toggleSidebarCollapsed: () => void;
    setSidebarCollapsed: (collapsed: boolean) => void;
    openCommandPalette: () => void;
    closeCommandPalette: () => void;
    toggleCommandPalette: () => void;
    setNotificationsOpen: (open: boolean) => void;
    setWidgetLibraryOpen: (open: boolean) => void;
    toggleDashboardEditMode: () => void;
    setActiveModal: (modal: string | null) => void;
}

export const useUIStore = create<UIState>()(
    persist(
        (set) => ({
            sidebarOpen: true,
            sidebarCollapsed: false,
            commandPaletteOpen: false,
            notificationsOpen: false,
            widgetLibraryOpen: false,
            dashboardEditMode: false,
            activeModal: null,

            toggleSidebar: () => set((s) => ({ sidebarOpen: !s.sidebarOpen })),
            setSidebarOpen: (open) => set({ sidebarOpen: open }),
            toggleSidebarCollapsed: () => set((s) => ({ sidebarCollapsed: !s.sidebarCollapsed })),
            setSidebarCollapsed: (collapsed) => set({ sidebarCollapsed: collapsed }),
            openCommandPalette: () => set({ commandPaletteOpen: true }),
            closeCommandPalette: () => set({ commandPaletteOpen: false }),
            toggleCommandPalette: () => set((s) => ({ commandPaletteOpen: !s.commandPaletteOpen })),
            setNotificationsOpen: (open) => set({ notificationsOpen: open }),
            setWidgetLibraryOpen: (open) => set({ widgetLibraryOpen: open }),
            toggleDashboardEditMode: () => set((s) => ({ dashboardEditMode: !s.dashboardEditMode })),
            setActiveModal: (modal) => set({ activeModal: modal }),
        }),
        {
            name: 'alphaforge-ui',
            partialize: (state) => ({
                sidebarCollapsed: state.sidebarCollapsed,
            }),
        }
    )
);
