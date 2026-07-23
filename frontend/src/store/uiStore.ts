import { create } from "zustand";

export type MonitorLayoutType = "single" | "dual" | "ultrawide" | "tablet";

export interface WidgetConfig {
    id: string;
    type: string;  // "market-overview" | "watchlist" | "news" | "alerts" | "portfolio-summary" | "ai-insights" | "risk-summary" | "recent-activity" | "performance-summary" | "calendar"
    name: string;
    x: number;
    y: number;
    w: number;
    h: number;
    collapsed?: boolean;
}

export interface NotificationItem {
    id: string;
    title: string;
    message: string;
    timestamp: string;
    read: boolean;
    pinned?: boolean;
    category: "system" | "trade" | "alert" | "ai";
}

interface UIState {
    // Sidebar
    sidebarOpen: boolean;
    sidebarCollapsed: boolean;
    activeModule: string;
    toggleSidebar: () => void;
    setSidebarCollapsed: (val: boolean) => void;
    setActiveModule: (moduleName: string) => void;

    // Theme
    theme: "dark" | "light" | "system";
    setTheme: (theme: "dark" | "light" | "system") => void;

    // Workspaces & Organizations
    currentWorkspaceId: string | null;
    currentOrgId: string | null;
    activeLayoutName: string;
    favorites: string[];
    pinnedItems: string[];
    recentlyOpened: string[];
    setWorkspace: (id: string | null) => void;
    setOrg: (id: string | null) => void;
    setActiveLayoutName: (name: string) => void;
    toggleFavorite: (path: string) => void;
    togglePin: (path: string) => void;
    addRecentlyOpened: (path: string) => void;

    // Notifications
    notifications: NotificationItem[];
    addNotification: (noti: Omit<NotificationItem, "id" | "timestamp" | "read">) => void;
    readNotification: (id: string) => void;
    dismissNotification: (id: string) => void;
    pinNotification: (id: string) => void;
    clearNotifications: () => void;

    // Dashboard Layout Configs
    viewMode: MonitorLayoutType;
    setViewMode: (mode: MonitorLayoutType) => void;
    widgets: WidgetConfig[];
    setWidgets: (widgets: WidgetConfig[]) => void;
    updateWidgetPosition: (id: string, x: number, y: number) => void;
    updateWidgetSize: (id: string, w: number, h: number) => void;
    toggleWidgetCollapse: (id: string) => void;
    resetWidgetLayout: () => void;
}

const DEFAULT_WIDGETS: WidgetConfig[] = [
    { id: "market-overview", type: "market-overview", name: "Market Overview", x: 0, y: 0, w: 6, h: 4 },
    { id: "watchlist", type: "watchlist", name: "Watchlist Desk", x: 6, y: 0, w: 6, h: 4 },
    { id: "portfolio-summary", type: "portfolio-summary", name: "Portfolio Summary", x: 0, y: 4, w: 8, h: 4 },
    { id: "ai-insights", type: "ai-insights", name: "AI Insights Pilot", x: 8, y: 4, w: 4, h: 4 },
    { id: "risk-summary", type: "risk-summary", name: "Risk Assessment Summary", x: 0, y: 8, w: 4, h: 3 },
    { id: "recent-activity", type: "recent-activity", name: "Recent Trade Activity", x: 4, y: 8, w: 4, h: 3 },
    { id: "alerts", type: "alerts", name: "Real-time Alerts Log", x: 8, y: 8, w: 4, h: 3 }
];

export const useUIStore = create<UIState>((set) => ({
    // Sidebar default values
    sidebarOpen: true,
    sidebarCollapsed: false,
    activeModule: "dashboard",
    toggleSidebar: () => set((state) => ({ sidebarOpen: !state.sidebarOpen })),
    setSidebarCollapsed: (val) => set({ sidebarCollapsed: val }),
    setActiveModule: (moduleName) => set({ activeModule: moduleName }),

    // Theme support
    theme: "dark",
    setTheme: (theme) => {
        if (typeof window !== "undefined") {
            const root = window.document.documentElement;
            root.classList.remove("light", "dark");
            if (theme === "system") {
                const systemTheme = window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
                root.classList.add(systemTheme);
            } else {
                root.classList.add(theme);
            }
            localStorage.setItem("theme", theme);
        }
        set({ theme });
    },

    // Workspace default values
    currentWorkspaceId: "default-workspace",
    currentOrgId: "default-org",
    activeLayoutName: "Alpha Default",
    favorites: [],
    pinnedItems: [],
    recentlyOpened: ["dashboard", "charts"],
    setWorkspace: (id) => set({ currentWorkspaceId: id }),
    setOrg: (id) => set({ currentOrgId: id }),
    setActiveLayoutName: (name) => set({ activeLayoutName: name }),
    toggleFavorite: (path) => set((state) => ({
        favorites: state.favorites.includes(path) ? state.favorites.filter((f) => f !== path) : [...state.favorites, path]
    })),
    togglePin: (path) => set((state) => ({
        pinnedItems: state.pinnedItems.includes(path) ? state.pinnedItems.filter((p) => p !== path) : [...state.pinnedItems, path]
    })),
    addRecentlyOpened: (path) => set((state) => {
        const list = state.recentlyOpened.filter((item) => item !== path);
        return { recentlyOpened: [path, ...list].slice(0, 5) };
    }),

    // Notifications placeholder seed
    notifications: [
        { id: "1", title: "Strategy Alert Triggered", message: "EMA crossover met on AAPL 5m chart.", timestamp: "10 mins ago", read: false, category: "alert" },
        { id: "2", title: "Portfolio Health Report", message: "Risk analysis complete. Daily VaR at 1.8%.", timestamp: "1 hour ago", read: false, category: "system" }
    ],
    addNotification: (noti) => set((state) => ({
        notifications: [
            {
                ...noti,
                id: Math.random().toString(),
                timestamp: "Just now",
                read: false
            },
            ...state.notifications
        ]
    })),
    readNotification: (id) => set((state) => ({
        notifications: state.notifications.map((n) => n.id === id ? { ...n, read: true } : n)
    })),
    dismissNotification: (id) => set((state) => ({
        notifications: state.notifications.filter((n) => n.id !== id)
    })),
    pinNotification: (id) => set((state) => ({
        notifications: state.notifications.map((n) => n.id === id ? { ...n, pinned: !n.pinned } : n)
    })),
    clearNotifications: () => set({ notifications: [] }),

    // Responsive Layout configuration
    viewMode: "single",
    setViewMode: (mode) => set({ viewMode: mode }),
    widgets: DEFAULT_WIDGETS,
    setWidgets: (widgets) => set({ widgets }),
    updateWidgetPosition: (id, x, y) => set((state) => ({
        widgets: state.widgets.map((w) => w.id === id ? { ...w, x, y } : w)
    })),
    updateWidgetSize: (id, w, h) => set((state) => ({
        widgets: state.widgets.map((widget) => widget.id === id ? { ...widget, w, h } : widget)
    })),
    toggleWidgetCollapse: (id) => set((state) => ({
        widgets: state.widgets.map((widget) => widget.id === id ? { ...widget, collapsed: !widget.collapsed } : widget)
    })),
    resetWidgetLayout: () => set({ widgets: DEFAULT_WIDGETS })
}));
