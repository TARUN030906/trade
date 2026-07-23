import { create } from "zustand";
import { SynchronizationEngine } from "../lib/offline/offline-sync";

export type DrawingTool =
    | "select"
    | "trendline"
    | "ray"
    | "horizontal"
    | "vertical"
    | "rectangle"
    | "fibonacci"
    | "arrow"
    | "text";

export interface PaneInfo {
    symbol: string;
    exchange: string;
    timeframe: string;
    chartType: string;
    overlays: string[];
}

interface WorkspaceState {
    layoutId: string | null;
    workspaceId: string | null;
    layoutType: "single" | "dual" | "quad" | "hex";
    panes: PaneInfo[];
    drawingTool: DrawingTool;
    magnetMode: boolean;

    // Multi-chart sync fields
    syncCrosshair: boolean;
    syncTimeframe: boolean;
    syncSymbol: boolean;

    // Shared interactions state
    sharedCrosshair: {
        timeIndex: number;
        price: number;
        timestamp: string | null;
    } | null;

    // Actions
    initializeWorkspace: (workspaceId: string) => void;
    setLayoutType: (type: "single" | "dual" | "quad" | "hex") => void;
    setDrawingTool: (tool: DrawingTool) => void;
    toggleMagnetMode: () => void;
    setSyncCrosshair: (sync: boolean) => void;
    setSyncTimeframe: (sync: boolean) => void;
    setSyncSymbol: (sync: boolean) => void;
    updateSharedCrosshair: (crosshair: { timeIndex: number; price: number; timestamp: string | null } | null) => void;
    updatePane: (index: number, updates: Partial<PaneInfo>) => void;
    setLayoutId: (id: string | null) => void;
    resetWorkspace: () => void;
}

const DEFAULT_PANES: PaneInfo[] = [
    { symbol: "RELIANCE", exchange: "NSE", timeframe: "1m", chartType: "candlestick", overlays: ["ema20", "sma50"] },
    { symbol: "TCS", exchange: "NSE", timeframe: "1m", chartType: "candlestick", overlays: [] },
    { symbol: "INFY", exchange: "NSE", timeframe: "5m", chartType: "candlestick", overlays: [] },
    { symbol: "NIFTY", exchange: "NSE", timeframe: "15m", chartType: "line", overlays: [] },
];

export const useWorkspaceStore = create<WorkspaceState>((set) => ({
    layoutId: null,
    workspaceId: null,
    layoutType: "single",
    panes: DEFAULT_PANES,
    drawingTool: "select",
    magnetMode: false,

    syncCrosshair: true,
    syncTimeframe: false,
    syncSymbol: false,
    sharedCrosshair: null,

    initializeWorkspace: (workspaceId: string) => {
        set({ workspaceId });
    },

    setLayoutType: (layoutType) => {
        set((state) => {
            // Auto-resize or fill pane definitions matching layout requirements
            const targetCount = layoutType === "single" ? 1 : layoutType === "dual" ? 2 : layoutType === "quad" ? 4 : 4;
            let newPanes = [...state.panes];
            if (newPanes.length < targetCount) {
                while (newPanes.length < targetCount) {
                    newPanes.push({
                        symbol: state.panes[0]?.symbol || "RELIANCE",
                        exchange: state.panes[0]?.exchange || "NSE",
                        timeframe: state.panes[0]?.timeframe || "1m",
                        chartType: state.panes[0]?.chartType || "candlestick",
                        overlays: [],
                    });
                }
            }

            // Queue configuration update
            SynchronizationEngine.queueLocalOperation(
                "UPDATE",
                "layout",
                state.layoutId || "main-layout",
                { layoutType, panes: newPanes }
            ).catch(err => console.error("Zustand PWA sync warning: ", err));

            return { layoutType, panes: newPanes };
        });
    },

    setDrawingTool: (drawingTool) => set({ drawingTool }),
    toggleMagnetMode: () => set((state) => ({ magnetMode: !state.magnetMode })),

    setSyncCrosshair: (syncCrosshair) => set({ syncCrosshair }),
    setSyncTimeframe: (syncTimeframe) => set({ syncTimeframe }),
    setSyncSymbol: (syncSymbol) => set({ syncSymbol }),

    updateSharedCrosshair: (sharedCrosshair) => set({ sharedCrosshair }),

    updatePane: (index, updates) => set((state) => {
        const updated = [...state.panes];
        if (index >= 0 && index < updated.length) {
            updated[index] = { ...updated[index], ...updates };

            // If symbol sync is enabled, propagate changes to other panes
            if (state.syncSymbol && updates.symbol) {
                for (let i = 0; i < updated.length; i++) {
                    if (i !== index) {
                        updated[i].symbol = updates.symbol;
                        if (updates.exchange) updated[i].exchange = updates.exchange;
                    }
                }
            }

            // If timeframe sync is enabled, propagate changes
            if (state.syncTimeframe && updates.timeframe) {
                for (let i = 0; i < updated.length; i++) {
                    if (i !== index) {
                        updated[i].timeframe = updates.timeframe;
                    }
                }
            }
        }

        // Queue configuration update
        SynchronizationEngine.queueLocalOperation(
            "UPDATE",
            "layout",
            state.layoutId || "main-layout",
            { layoutType: state.layoutType, panes: updated }
        ).catch(err => console.error("Zustand PWA sync warning: ", err));

        return { panes: updated };
    }),

    setLayoutId: (layoutId) => set({ layoutId }),

    resetWorkspace: () => set({
        layoutId: null,
        layoutType: "single",
        panes: DEFAULT_PANES,
        drawingTool: "select",
        magnetMode: false,
        syncCrosshair: true,
        syncTimeframe: false,
        syncSymbol: false,
        sharedCrosshair: null,
    }),
}));

// Global event listener to apply external sync snapshots
if (typeof window !== "undefined") {
    window.addEventListener("alphaforge:sync-complete", (event: any) => {
        const { workspaceConfig } = event.detail;
        if (workspaceConfig) {
            const layoutData = workspaceConfig.dashboard_layouts || {};
            useWorkspaceStore.setState({
                layoutType: layoutData.layoutType || "single",
                panes: layoutData.panes || DEFAULT_PANES
            });
        }
    });
}

